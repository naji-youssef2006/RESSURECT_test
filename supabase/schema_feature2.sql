-- Feature 2 schema
-- Run in Supabase SQL Editor after schema.sql

alter table films add column if not exists theme_score numeric(5,2);

create table if not exists modern_films (
  tmdb_id      integer primary key,
  title        text,
  release_year smallint,
  genres       jsonb,
  keywords     jsonb
);
alter table modern_films enable row level security;
create policy "modern_films_public_read" on modern_films for select using (true);

create table if not exists theme_baseline (
  term       text primary key,
  frequency  integer not null,
  term_type  text not null
);
alter table theme_baseline enable row level security;
create policy "theme_baseline_public_read" on theme_baseline for select using (true);

create table if not exists film_extras (
  tmdb_id             integer primary key references films(tmdb_id),
  theme_score         numeric(5,2),
  remake_status       text,
  wikidata_checked_at timestamptz,
  cast_suggestions    jsonb,
  crew_suggestions    jsonb,
  similar_remakes     jsonb,
  computed_at         timestamptz default now()
);
alter table film_extras enable row level security;
create policy "film_extras_public_read" on film_extras for select using (true);
