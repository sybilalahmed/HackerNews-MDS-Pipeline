
      -- back compat for old kwarg name
  
  
  
        
            
            
            
            
        
    

    

    merge into "HN_Analytics"."dbo"."dim_posts" as DBT_INTERNAL_DEST
        using "HN_Analytics"."dbo"."dim_posts__dbt_tmp" as DBT_INTERNAL_SOURCE
        on ((DBT_INTERNAL_SOURCE.post_id = DBT_INTERNAL_DEST.post_id))

    
    when matched then update set
        "post_id" = DBT_INTERNAL_SOURCE."post_id","title" = DBT_INTERNAL_SOURCE."title","type" = DBT_INTERNAL_SOURCE."type","url" = DBT_INTERNAL_SOURCE."url","created_at_timestamp" = DBT_INTERNAL_SOURCE."created_at_timestamp","ingestion_timestamp" = DBT_INTERNAL_SOURCE."ingestion_timestamp"
    

    when not matched then insert
        ("post_id", "title", "type", "url", "created_at_timestamp", "ingestion_timestamp")
    values
        ("post_id", "title", "type", "url", "created_at_timestamp", "ingestion_timestamp")

;

  