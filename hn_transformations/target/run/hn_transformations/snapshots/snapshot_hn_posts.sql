
      
  
    
  
    
  
    
  
    
  
    
  
    
  
    
  
    
  
    
  
    
  
    
  
    
  
    
  update DBT_INTERNAL_DEST
  set dbt_valid_to = DBT_INTERNAL_SOURCE.dbt_valid_to
  from "dbo"."snapshot_hn_posts" as DBT_INTERNAL_DEST
  inner join "dbo"."snapshot_hn_posts__dbt_tmp" as DBT_INTERNAL_SOURCE
  on DBT_INTERNAL_SOURCE.dbt_scd_id = DBT_INTERNAL_DEST.dbt_scd_id
  where DBT_INTERNAL_SOURCE.dbt_change_type in ('update', 'delete')
  
    and DBT_INTERNAL_DEST.dbt_valid_to is null
  
  
    OPTION (LABEL = 'dbt-sqlserver');


  insert into "dbo"."snapshot_hn_posts" ("item_id", "title", "author", "score", "comment_count", "post_url", "post_type", "post_time_epoch", "extracted_at", "dbt_updated_at", "dbt_valid_from", "dbt_valid_to", "dbt_scd_id")
  select DBT_INTERNAL_SOURCE."item_id", DBT_INTERNAL_SOURCE."title", DBT_INTERNAL_SOURCE."author", DBT_INTERNAL_SOURCE."score", DBT_INTERNAL_SOURCE."comment_count", DBT_INTERNAL_SOURCE."post_url", DBT_INTERNAL_SOURCE."post_type", DBT_INTERNAL_SOURCE."post_time_epoch", DBT_INTERNAL_SOURCE."extracted_at", DBT_INTERNAL_SOURCE."dbt_updated_at", DBT_INTERNAL_SOURCE."dbt_valid_from", DBT_INTERNAL_SOURCE."dbt_valid_to", DBT_INTERNAL_SOURCE."dbt_scd_id" from "dbo"."snapshot_hn_posts__dbt_tmp" as DBT_INTERNAL_SOURCE
  where  DBT_INTERNAL_SOURCE.dbt_change_type = 'insert'
  
    OPTION (LABEL = 'dbt-sqlserver');


  