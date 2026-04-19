"""BigQuery client for GDELT data access."""

import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any

import structlog
from google.cloud import bigquery
from google.cloud.bigquery import Row

from app.config import settings
from app.core.circuit_breaker import CircuitBreaker, circuit_breaker_registry
from app.core.rate_limiter import RateLimiter, rate_limiter_registry

logger = structlog.get_logger()


class BigQueryClient:
    """Client for querying GDELT data from BigQuery."""

    _instance: "BigQueryClient | None" = None
    _lock = asyncio.Lock()

    def __new__(cls) -> "BigQueryClient":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if hasattr(self, "_initialized"):
            return

        self._config = settings.bigquery
        self._client: bigquery.Client | None = None
        self._circuit_breaker = circuit_breaker_registry.get("bigquery")
        
        self._rate_limiter = rate_limiter_registry.get(
            name="bigquery",
            calls=100,
            period=60,
        )
        
        self._initialized = True

    async def connect(self) -> None:
        """Establish connection to BigQuery."""
        if self._client is not None:
            return

        try:
            loop = asyncio.get_event_loop()
            
            # Connect using YOUR project credentials for billing
            if self._config.credentials_path:
                self._client = await loop.run_in_executor(
                    None,
                    lambda: bigquery.Client.from_service_account_json(
                        self._config.credentials_path,
                        project=self._config.project_id,
                    )
                )
            else:
                self._client = await loop.run_in_executor(
                    None,
                    lambda: bigquery.Client(project=self._config.project_id)
                )

            logger.info(
                "bigquery_connected",
                project=self._config.project_id,
                dataset=self._config.dataset,
            )
        except Exception as e:
            logger.error("bigquery_connection_failed", error=str(e))
            raise

    async def disconnect(self) -> None:
        if self._client:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._client.close)
            self._client = None
            logger.info("bigquery_disconnected")

    def _to_gdelt_date(self, dt: datetime) -> int:
        """Convert datetime to GDELT integer format (YYYYMMDDHHMMSS)."""
        return int(dt.strftime("%Y%m%d%H%M%S"))

    def _to_gdelt_sqldate(self, dt: datetime) -> int:
        """Convert datetime to GDELT SQLDATE format (YYYYMMDD)."""
        return int(dt.strftime("%Y%m%d"))

    async def fetch_recent_events(
        self,
        hours: int = 24,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        """Fetch recent events from GDELT."""
        end_time = datetime.now(timezone.utc)
        start_time = end_time - timedelta(hours=hours)

        # Convert timestamps to GDELT Integer format for performance
        start_int = self._to_gdelt_date(start_time)
        end_int = self._to_gdelt_date(end_time)

        query = f"""
        SELECT
            GLOBALEVENTID as id,
            SQLDATE as date,
            DATEADDED as datetime_added,
            SOURCEURL as source_url,
            Actor1Code as actor1_code,
            Actor1Name as actor1_name,
            Actor1CountryCode as actor1_country_code,
            Actor2Code as actor2_code,
            Actor2Name as actor2_name,
            Actor2CountryCode as actor2_country_code,
            EventCode as event_code,
            EventBaseCode as event_base_code,
            EventRootCode as event_root_code,
            QuadClass as quad_class,
            GoldsteinScale as goldstein_scale,
            NumMentions as num_mentions,
            NumSources as num_sources,
            NumArticles as num_articles,
            AvgTone as avg_tone,
            ActionGeo_Type as action_geo_type,
            ActionGeo_FullName as action_geo_full_name,
            ActionGeo_CountryCode as action_geo_country_code,
            ActionGeo_ADM1Code as action_geo_adm1_code,
            ActionGeo_Lat as action_geo_lat,
            ActionGeo_Long as action_geo_lon,
            ActionGeo_FeatureID as action_geo_feature_id
        FROM `gdelt-bq.{self._config.dataset}.events`
        WHERE DATEADDED >= @start_int
          AND DATEADDED < @end_int
        ORDER BY DATEADDED DESC
        LIMIT @limit
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("start_int", "INT64", start_int),
                bigquery.ScalarQueryParameter("end_int", "INT64", end_int),
                bigquery.ScalarQueryParameter("limit", "INT64", limit or self._config.max_results),
            ]
        )

        return await self._execute_query(query, job_config)

    async def fetch_events_by_date_range(
        self,
        start_date: datetime,
        end_date: datetime,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        
        # Convert to SQLDATE integers (YYYYMMDD)
        start_int = self._to_gdelt_sqldate(start_date)
        end_int = self._to_gdelt_sqldate(end_date)

        query = f"""
        SELECT
            GLOBALEVENTID as id,
            SQLDATE as date,
            DATEADDED as datetime_added,
            SOURCEURL as source_url,
            Actor1Code as actor1_code,
            Actor1Name as actor1_name,
            Actor1CountryCode as actor1_country_code,
            Actor2Code as actor2_code,
            Actor2Name as actor2_name,
            Actor2CountryCode as actor2_country_code,
            EventCode as event_code,
            EventBaseCode as event_base_code,
            EventRootCode as event_root_code,
            QuadClass as quad_class,
            GoldsteinScale as goldstein_scale,
            NumMentions as num_mentions,
            NumSources as num_sources,
            NumArticles as num_articles,
            AvgTone as avg_tone,
            ActionGeo_Type as action_geo_type,
            ActionGeo_FullName as action_geo_full_name,
            ActionGeo_CountryCode as action_geo_country_code,
            ActionGeo_ADM1Code as action_geo_adm1_code,
            ActionGeo_Lat as action_geo_lat,
            ActionGeo_Long as action_geo_lon,
            ActionGeo_FeatureID as action_geo_feature_id
        FROM `gdelt-bq.{self._config.dataset}.events`
        WHERE SQLDATE >= @start_int
          AND SQLDATE < @end_int
        ORDER BY SQLDATE DESC
        LIMIT @limit
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("start_int", "INT64", start_int),
                bigquery.ScalarQueryParameter("end_int", "INT64", end_int),
                bigquery.ScalarQueryParameter("limit", "INT64", limit or self._config.max_results),
            ]
        )

        return await self._execute_query(query, job_config)

    async def fetch_events_by_country(
        self,
        country_code: str,
        days: int = 7,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=days)
        
        # Convert to SQLDATE integers
        start_int = self._to_gdelt_sqldate(start_date)
        end_int = self._to_gdelt_sqldate(end_date)

        query = f"""
        SELECT
            GLOBALEVENTID as id,
            SQLDATE as date,
            DATEADDED as datetime_added,
            SOURCEURL as source_url,
            Actor1Code as actor1_code,
            Actor1Name as actor1_name,
            Actor1CountryCode as actor1_country_code,
            Actor2Code as actor2_code,
            Actor2Name as actor2_name,
            Actor2CountryCode as actor2_country_code,
            EventCode as event_code,
            EventBaseCode as event_base_code,
            EventRootCode as event_root_code,
            QuadClass as quad_class,
            GoldsteinScale as goldstein_scale,
            NumMentions as num_mentions,
            NumSources as num_sources,
            NumArticles as num_articles,
            AvgTone as avg_tone,
            ActionGeo_Type as action_geo_type,
            ActionGeo_FullName as action_geo_full_name,
            ActionGeo_CountryCode as action_geo_country_code,
            ActionGeo_ADM1Code as action_geo_adm1_code,
            ActionGeo_Lat as action_geo_lat,
            ActionGeo_Long as action_geo_lon,
            ActionGeo_FeatureID as action_geo_feature_id
        FROM `gdelt-bq.{self._config.dataset}.events`
        WHERE ActionGeo_CountryCode = @country_code
          AND SQLDATE >= @start_int
          AND SQLDATE < @end_int
        ORDER BY SQLDATE DESC
        LIMIT @limit
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("country_code", "STRING", country_code),
                bigquery.ScalarQueryParameter("start_int", "INT64", start_int),
                bigquery.ScalarQueryParameter("end_int", "INT64", end_int),
                bigquery.ScalarQueryParameter("limit", "INT64", limit or self._config.max_results),
            ]
        )

        return await self._execute_query(query, job_config)

    async def _execute_query(
        self,
        query: str,
        job_config: bigquery.QueryJobConfig | None = None,
    ) -> list[dict[str, Any]]:
        """Execute BigQuery query with circuit breaker and rate limiting."""
        if not self._client:
            raise RuntimeError("BigQuery client not connected")

        await self._rate_limiter.wait_for_token()

        async def _execute():
            loop = asyncio.get_event_loop()
            
            query_job = await loop.run_in_executor(
                None,
                lambda: self._client.query(
                    query,
                    job_config=job_config,
                    timeout=self._config.timeout_seconds,
                )
            )

            results = await loop.run_in_executor(
                None,
                lambda: query_job.result(
                    timeout=self._config.timeout_seconds
                )
            )

            events = []
            for row in results:
                event = self._row_to_dict(row)
                events.append(event)

            logger.info(
                "bigquery_query_completed",
                rows_returned=len(events),
                bytes_processed=query_job.total_bytes_processed,
            )

            return events

        return await self._circuit_breaker.call(_execute)

    def _row_to_dict(self, row: Row) -> dict[str, Any]:
        """Convert BigQuery row to dictionary."""
        return {
            "id": row.id,
            "date": row.date,
            "datetime_added": row.datetime_added,
            "source_url": row.source_url,
            "actor1_code": row.actor1_code,
            "actor1_name": row.actor1_name,
            "actor1_country_code": row.actor1_country_code,
            "actor2_code": row.actor2_code,
            "actor2_name": row.actor2_name,
            "actor2_country_code": row.actor2_country_code,
            "event_code": row.event_code,
            "event_base_code": row.event_base_code,
            "event_root_code": row.event_root_code,
            "quad_class": row.quad_class,
            "goldstein_scale": row.goldstein_scale,
            "num_mentions": row.num_mentions,
            "num_sources": row.num_sources,
            "num_articles": row.num_articles,
            "avg_tone": row.avg_tone,
            "action_geo_type": row.action_geo_type,
            "action_geo_full_name": row.action_geo_full_name,
            "action_geo_country_code": row.action_geo_country_code,
            "action_geo_adm1_code": row.action_geo_adm1_code,
            "action_geo_lat": row.action_geo_lat,
            "action_geo_lon": row.action_geo_lon,
            "action_geo_feature_id": row.action_geo_feature_id,
        }

    def get_metrics(self) -> dict[str, Any]:
        return {
            "circuit_breaker": self._circuit_breaker.get_metrics(),
            "rate_limiter": self._rate_limiter.get_metrics(),
        }


# Global client instance
bigquery_client = BigQueryClient()