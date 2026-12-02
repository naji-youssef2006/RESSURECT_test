-- Feature 4: intentions (co-creation wall)
create table if not exists intentions (
  id         bigserial primary key,
  tmdb_id    integer not null,
  author     text not null,
  role       text not null,  -- 'creator' or 'cinephile'
  title      text not null,
  body       text not null,
  created_at timestamptz default now()
);
alter table intentions enable row level security;
create policy "intentions_public_read" on intentions for select using (true);

create table if not exists intention_comments (
  id           bigserial primary key,
  intention_id bigint not null references intentions(id) on delete cascade,
  author       text not null,
  role         text not null,
  body         text not null,
  created_at   timestamptz default now()
);
alter table intention_comments enable row level security;
create policy "intention_comments_public_read" on intention_comments for select using (true);
