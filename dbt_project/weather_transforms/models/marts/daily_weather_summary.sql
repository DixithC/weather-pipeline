-- models/marts/daily_weather_summary.sql
-- This model aggregates hourly data into a daily summary per city
-- This is what a dashboard or analyst would actually use

SELECT
    city,
    country,
    recorded_date                           AS date,

    -- Temperature stats for the day
    ROUND(AVG(temp_celsius), 2)             AS avg_temp_celsius,
    ROUND(MAX(temp_celsius), 2)             AS max_temp_celsius,
    ROUND(MIN(temp_celsius), 2)             AS min_temp_celsius,

    -- Comfort metrics
    ROUND(AVG(feels_like_celsius), 2)       AS avg_feels_like,
    ROUND(AVG(humidity_percent), 0)         AS avg_humidity_percent,
    ROUND(AVG(wind_speed_mps), 2)           AS avg_wind_speed_mps,
    ROUND(AVG(cloud_cover_percent), 0)      AS avg_cloud_cover_percent,

    -- Most common condition of the day
    MAX_BY(condition_description, temp_celsius) AS peak_condition,

    -- How many hourly readings we have for this day
    COUNT(*)                                AS total_readings

FROM {{ ref('stg_weather') }}

GROUP BY city, country, recorded_date
ORDER BY recorded_date DESC, avg_temp_celsius DESC