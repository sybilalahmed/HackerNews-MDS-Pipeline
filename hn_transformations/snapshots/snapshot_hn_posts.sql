{% snapshot snapshot_hn_posts %}

{{
    config(
      target_database='HN_Analytics',
      target_schema='dbo',
      unique_key='item_id',

      strategy='check',
      check_cols=['score', 'comment_count'],
    )
}}

select
    item_id,
    title,
    author,
    score,
    comment_count,
    post_url,
    post_type,
    post_time_epoch,
    extracted_at
from {{ source('dbo', 'stg_raw_hn_posts') }}

{% endsnapshot %}