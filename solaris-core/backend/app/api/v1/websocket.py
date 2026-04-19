"""WebSocket endpoints for real-time data streaming."""

import asyncio
import json
from typing import Any

import structlog
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status

from app.clients.finnhub_client import finnhub_client
from app.services.market_data_service import MarketDataService

logger = structlog.get_logger()
router = APIRouter(tags=["WebSocket"])


class ConnectionManager:
    """Manages WebSocket connections and subscriptions."""

    def __init__(self) -> None:
        """Initialize connection manager."""
        self.active_connections: dict[str, WebSocket] = {}
        self.subscriptions: dict[str, set[str]] = {}  # symbol -> set of connection IDs
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket, client_id: str) -> None:
        """Accept and register new connection.
        
        Args:
            websocket: WebSocket connection.
            client_id: Unique client identifier.
        """
        await websocket.accept()
        async with self._lock:
            self.active_connections[client_id] = websocket
            self.subscriptions[client_id] = set()
        
        logger.info("websocket_client_connected", client_id=client_id)

    async def disconnect(self, client_id: str) -> None:
        """Unregister and close connection.
        
        Args:
            client_id: Unique client identifier.
        """
        async with self._lock:
            if client_id in self.active_connections:
                del self.active_connections[client_id]
            if client_id in self.subscriptions:
                del self.subscriptions[client_id]
        
        logger.info("websocket_client_disconnected", client_id=client_id)

    async def subscribe(self, client_id: str, symbol: str) -> None:
        """Subscribe client to symbol updates.
        
        Args:
            client_id: Client identifier.
            symbol: Stock symbol to subscribe to.
        """
        async with self._lock:
            if client_id in self.subscriptions:
                self.subscriptions[client_id].add(symbol.upper())
        
        logger.debug("websocket_subscription_added", client_id=client_id, symbol=symbol)

    async def unsubscribe(self, client_id: str, symbol: str) -> None:
        """Unsubscribe client from symbol updates.
        
        Args:
            client_id: Client identifier.
            symbol: Stock symbol to unsubscribe from.
        """
        async with self._lock:
            if client_id in self.subscriptions:
                self.subscriptions[client_id].discard(symbol.upper())
        
        logger.debug("websocket_subscription_removed", client_id=client_id, symbol=symbol)

    async def send_message(self, client_id: str, message: dict[str, Any]) -> None:
        """Send message to specific client.
        
        Args:
            client_id: Target client identifier.
            message: Message to send.
        """
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_json(message)
            except Exception as e:
                logger.warning("websocket_send_failed", client_id=client_id, error=str(e))

    async def broadcast(self, message: dict[str, Any], symbol: str | None = None) -> None:
        """Broadcast message to all or subscribed clients.
        
        Args:
            message: Message to broadcast.
            symbol: Optional symbol filter - only send to subscribed clients.
        """
        disconnected = []
        
        async with self._lock:
            for client_id, websocket in self.active_connections.items():
                try:
                    # If symbol specified, only send to subscribed clients
                    if symbol and client_id in self.subscriptions:
                        if symbol.upper() not in self.subscriptions[client_id]:
                            continue
                    
                    await websocket.send_json(message)
                except Exception as e:
                    logger.warning("websocket_broadcast_failed", client_id=client_id, error=str(e))
                    disconnected.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected:
            await self.disconnect(client_id)


# Global connection manager
manager = ConnectionManager()


@router.websocket("/ws/market")
async def market_websocket(websocket: WebSocket) -> None:
    """WebSocket endpoint for real-time market data.
    
    Supports subscriptions to stock symbols for price updates.
    
    Message format:
    - Subscribe: {"action": "subscribe", "symbols": ["AAPL", "MSFT"]}
    - Unsubscribe: {"action": "unsubscribe", "symbols": ["AAPL"]}
    - Ping: {"action": "ping"}
    
    Server messages:
    - Quote update: {"type": "quote", "symbol": "AAPL", "data": {...}}
    - Error: {"type": "error", "message": "..."}
    """
    client_id = f"{websocket.client.host}:{websocket.client.port}"
    
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            # Receive message from client
            try:
                data = await websocket.receive_json()
            except json.JSONDecodeError:
                await manager.send_message(client_id, {
                    "type": "error",
                    "message": "Invalid JSON format",
                })
                continue
            
            action = data.get("action")
            
            if action == "subscribe":
                symbols = data.get("symbols", [])
                if isinstance(symbols, str):
                    symbols = [symbols]
                
                for symbol in symbols:
                    await manager.subscribe(client_id, symbol)
                
                await manager.send_message(client_id, {
                    "type": "subscribed",
                    "symbols": symbols,
                })
                
                # Send initial data
                await _send_initial_quotes(client_id, symbols)
                
            elif action == "unsubscribe":
                symbols = data.get("symbols", [])
                if isinstance(symbols, str):
                    symbols = [symbols]
                
                for symbol in symbols:
                    await manager.unsubscribe(client_id, symbol)
                
                await manager.send_message(client_id, {
                    "type": "unsubscribed",
                    "symbols": symbols,
                })
                
            elif action == "ping":
                await manager.send_message(client_id, {
                    "type": "pong",
                    "timestamp": asyncio.get_event_loop().time(),
                })
                
            else:
                await manager.send_message(client_id, {
                    "type": "error",
                    "message": f"Unknown action: {action}",
                })
                
    except WebSocketDisconnect:
        await manager.disconnect(client_id)
    except Exception as e:
        logger.error("websocket_error", client_id=client_id, error=str(e))
        await manager.disconnect(client_id)


async def _send_initial_quotes(client_id: str, symbols: list[str]) -> None:
    """Send initial quote data for subscribed symbols.
    
    Args:
        client_id: Client identifier.
        symbols: List of symbols to fetch.
    """
    try:
        await finnhub_client.connect()
        
        for symbol in symbols:
            try:
                quote = await finnhub_client.get_quote(symbol)
                await manager.send_message(client_id, {
                    "type": "quote",
                    "symbol": symbol.upper(),
                    "data": quote,
                })
            except Exception as e:
                logger.warning("initial_quote_fetch_failed", symbol=symbol, error=str(e))
                await manager.send_message(client_id, {
                    "type": "error",
                    "symbol": symbol,
                    "message": f"Failed to fetch quote: {str(e)}",
                })
    except Exception as e:
        logger.error("initial_quotes_failed", error=str(e))


async def broadcast_market_update(symbol: str, data: dict[str, Any]) -> None:
    """Broadcast market update to subscribed clients.
    
    Args:
        symbol: Stock symbol.
        data: Quote data.
    """
    await manager.broadcast({
        "type": "quote",
        "symbol": symbol.upper(),
        "data": data,
    }, symbol=symbol)


# Background task for periodic market data updates
async def market_data_broadcast_task() -> None:
    """Background task to periodically broadcast market data updates.
    
    This task runs continuously and fetches quotes for all subscribed symbols,
    broadcasting updates to connected clients.
    """
    logger.info("market_data_broadcast_task_started")
    
    while True:
        try:
            # Get all unique subscribed symbols
            all_symbols: set[str] = set()
            async with manager._lock:
                for symbols in manager.subscriptions.values():
                    all_symbols.update(symbols)
            
            if all_symbols:
                await finnhub_client.connect()
                
                # Fetch quotes in batches to respect rate limits
                symbol_list = list(all_symbols)
                batch_size = 10  # Finnhub allows 60/minute, so we batch
                
                for i in range(0, len(symbol_list), batch_size):
                    batch = symbol_list[i:i + batch_size]
                    
                    for symbol in batch:
                        try:
                            quote = await finnhub_client.get_quote(symbol)
                            await broadcast_market_update(symbol, quote)
                        except Exception as e:
                            logger.warning("market_update_failed", symbol=symbol, error=str(e))
                    
                    # Small delay between batches
                    if i + batch_size < len(symbol_list):
                        await asyncio.sleep(1)
            
            # Wait before next update cycle
            await asyncio.sleep(30)  # Update every 30 seconds
            
        except asyncio.CancelledError:
            logger.info("market_data_broadcast_task_cancelled")
            break
        except Exception as e:
            logger.error("market_data_broadcast_task_error", error=str(e))
            await asyncio.sleep(60)  # Wait longer on error
