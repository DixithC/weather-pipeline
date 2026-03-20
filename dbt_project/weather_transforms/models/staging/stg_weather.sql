-- models/staging/stg_weather.sql
-- This model takes the raw nested JSON data and flattens it into clean columns

SELECT
    CAST(id AS VARCHAR)                     AS weather_id,
    name                                    AS city,
    sys.country                             AS country,
    coord.lat                               AS latitude,
    coord.lon                               AS longitude,

    -- Convert Unix timestamp to readable datetime
    FROM_UNIXTIME(dt)                       AS recorded_at,
    DATE(FROM_UNIXTIME(dt))                 AS recorded_date,
    HOUR(FROM_UNIXTIME(dt))                 AS recorded_hour,

    -- Temperature (already in Celsius because we used units=metric)
    ROUND(main.temp, 2)                     AS temp_celsius,
    ROUND(main.feels_like, 2)               AS feels_like_celsius,
    ROUND(main.temp_min, 2)                 AS temp_min_celsius,
    ROUND(main.temp_max, 2)                 AS temp_max_celsius,

    -- Other weather metrics
    main.humidity                           AS humidity_percent,
    main.pressure                           AS pressure_hpa,
    ROUND(wind.speed, 2)                    AS wind_speed_mps,
    wind.deg                                AS wind_direction_deg,
    clouds.all                              AS cloud_cover_percent,
    visibility,

    -- Weather condition (first element of the array)
    weather[1].main                         AS condition_main,
    weather[1].description                  AS condition_description,

    -- When we fetched it
    CAST(from_iso8601_timestamp(fetched_at) AS TIMESTAMP) AS fetched_at




FROM {{ source('weather_db', 'weather') }}

WHERE name IS NOT NULL