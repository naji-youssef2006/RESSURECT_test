-- Feature 3: comments and reactions
create table if not exists comments (
  id        bigserial primary key,
  tmdb_id   integer not null,
  author    text not null,
  body      text not null,
  created_at timestamptz default now()
);
alter table comments enable row level security;
create policy "comments_public_read" on comments for select using (true);
-- writes go through the server (service role), so no public write policy

create table if not exists reactions (
  id         bigserial primary key,
  tmdb_id    integer not null,
  reaction   text not null,
  count      integer not null default 0,
  unique (tmdb_id, reaction)
);
alter table reactions enable row level security;
create policy "reactions_public_read" on reactions for select using (true);

insert into reactions (tmdb_id, reaction, count) values
  (278,'heart',0),(278,'like',0),(278,'dislike',0),(278,'fire',0),(278,'wow',0),
  (238,'heart',0),(238,'like',0),(238,'dislike',0),(238,'fire',0),(238,'wow',0),
  (424,'heart',0),(424,'like',0),(424,'dislike',0),(424,'fire',0),(424,'wow',0),
  (680,'heart',0),(680,'like',0),(680,'dislike',0),(680,'fire',0),(680,'wow',0),
  (769,'heart',0),(769,'like',0),(769,'dislike',0),(769,'fire',0),(769,'wow',0)
on conflict (tmdb_id, reaction) do nothing;
