
  
    USE [HN_Analytics];
    USE [HN_Analytics];
    
    

    

    
    USE [HN_Analytics];
    EXEC('
        create view "dbo"."dim_users__dbt_tmp__dbt_tmp_vw" as 

WITH raw_source AS (
    SELECT 
        author,
        extracted_at
    FROM "HN_Analytics"."dbo"."stg_raw_hn_posts"
    WHERE author IS NOT NULL AND TRIM(author) <> ''''
),

user_metrics AS (
    SELECT
        TRIM(author) AS author_username,
    
        MIN(extracted_at) OVER (PARTITION BY author) AS first_seen_at,
        MAX(extracted_at) OVER (PARTITION BY author) AS last_seen_at,
        ROW_NUMBER() OVER (PARTITION BY author ORDER BY extracted_at DESC) AS row_num
    FROM raw_source
)

SELECT
    author_username,
    first_seen_at,
    last_seen_at
FROM user_metrics
WHERE row_num = 1;
    ')

EXEC('
            SELECT * INTO "HN_Analytics"."dbo"."dim_users__dbt_tmp" FROM "HN_Analytics"."dbo"."dim_users__dbt_tmp__dbt_tmp_vw" 
    OPTION (LABEL = ''dbt-sqlserver'');

        ')

    
    EXEC('DROP VIEW IF EXISTS dbo.dim_users__dbt_tmp__dbt_tmp_vw')



    
    use [HN_Analytics];
    if EXISTS (
        SELECT *
        FROM sys.indexes with (nolock)
        WHERE name = 'dbo_dim_users__dbt_tmp_cci'
        AND object_id=object_id('dbo_dim_users__dbt_tmp')
    )
    DROP index "dbo"."dim_users__dbt_tmp".dbo_dim_users__dbt_tmp_cci
    CREATE CLUSTERED COLUMNSTORE INDEX dbo_dim_users__dbt_tmp_cci
    ON "dbo"."dim_users__dbt_tmp"

   


  