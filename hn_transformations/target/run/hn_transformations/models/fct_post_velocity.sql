
  
    USE [HN_Analytics];
    USE [HN_Analytics];
    
    

    

    
    USE [HN_Analytics];
    EXEC('
        create view "dbo"."fct_post_velocity__dbt_tmp__dbt_tmp_vw" as 

WITH base_metrics AS (
    SELECT
        f.post_id,
        f.score AS post_score,
        f.comment_count,
        f.ingestion_timestamp AS snapshot_at,
      
        DATEDIFF(
            HOUR, 
            DATEADD(SECOND, p.created_at_timestamp, ''1970-01-01 00:00:00''), 
            f.ingestion_timestamp
        ) AS post_age_hours
    FROM "HN_Analytics"."dbo"."fct_engagement" f
    JOIN "HN_Analytics"."dbo"."dim_posts" p ON f.post_id = p.post_id
),

calculated_gravity AS (
    SELECT
        post_id,
        post_score,
        comment_count,
        post_age_hours,
       
        CAST(
            (post_score - 1) / POWER((CASE WHEN post_age_hours < 0 THEN 0 ELSE post_age_hours END + 2), 1.8) 
            AS DECIMAL(18, 4)
        ) AS gravity_score
    FROM base_metrics
)

SELECT
    post_id,
    post_score,
    comment_count,
    post_age_hours,
    gravity_score,
    DENSE_RANK() OVER (ORDER BY gravity_score DESC) AS velocity_rank
FROM calculated_gravity;
    ')

EXEC('
            SELECT * INTO "HN_Analytics"."dbo"."fct_post_velocity__dbt_tmp" FROM "HN_Analytics"."dbo"."fct_post_velocity__dbt_tmp__dbt_tmp_vw" 
    OPTION (LABEL = ''dbt-sqlserver'');

        ')

    
    EXEC('DROP VIEW IF EXISTS dbo.fct_post_velocity__dbt_tmp__dbt_tmp_vw')



    
    use [HN_Analytics];
    if EXISTS (
        SELECT *
        FROM sys.indexes with (nolock)
        WHERE name = 'dbo_fct_post_velocity__dbt_tmp_cci'
        AND object_id=object_id('dbo_fct_post_velocity__dbt_tmp')
    )
    DROP index "dbo"."fct_post_velocity__dbt_tmp".dbo_fct_post_velocity__dbt_tmp_cci
    CREATE CLUSTERED COLUMNSTORE INDEX dbo_fct_post_velocity__dbt_tmp_cci
    ON "dbo"."fct_post_velocity__dbt_tmp"

   


  