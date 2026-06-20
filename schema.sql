-- Schema sugerido (ajuste nomes/colunas se necessário)

create table if not exists public.contatos (
  id bigserial primary key,
  nome_contato text not null,
  phone_1 text,
  phone_2 text,
  phone_3 text,
  created_at timestamptz not null default now()
);

-- Índices úteis
create index if not exists contatos_created_at_idx on public.contatos (created_at);

