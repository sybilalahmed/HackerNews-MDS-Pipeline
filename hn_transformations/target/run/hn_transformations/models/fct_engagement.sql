
      -- back compat for old kwarg name
  
  
  
        
            
            
            
            
        
    

    

    merge into "HN_Analytics"."dbo"."fct_engagement" as DBT_INTERNAL_DEST
        using "HN_Analytics"."dbo"."fct_engagement__dbt_tmp" as DBT_INTERNAL_SOURCE
        on ((DBT_INTERNAL_SOURCE.engagement_id = DBT_INTERNAL_DEST.engagement_id))

    
    when matched then update set
        "engagement_id" = DBT_INTERNAL_SOURCE."engagement_id","post_id" = DBT_INTERNAL_SOURCE."post_id","score" = DBT_INTERNAL_SOURCE."score","comment_count" = DBT_INTERNAL_SOURCE."comment_count","ingestion_timestamp" = DBT_INTERNAL_SOURCE."ingestion_timestamp"
    

    when not matched then insert
        ("engagement_id", "post_id", "score", "comment_count", "ingestion_timestamp")
    values
        ("engagement_id", "post_id", "score", "comment_count", "ingestion_timestamp")

;

  