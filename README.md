# Desafio B2BFlow — Integração Supabase + Z-API (Python)

Projeto em Python que lê **contatos cadastrados no Supabase** e envia automaticamente uma mensagem personalizada via **Z-API**.

A mensagem enviada segue o template exigido pelo desafio:

> `Olá, <nome_contato> tudo bem com você?`

O envio é realizado para **até 3 números** por contato (`phone_1`, `phone_2`, `phone_3`).

---

## Arquitetura / Fluxo

1. **Configurações**
   - `settings.py` carrega variáveis do `.env` (Supabase e Z-API) e valida campos obrigatórios.

2. **Supabase (leitura de contatos)**
   - `supabase_client.py` cria o cliente do Supabase e faz uma query na tabela configurada.
   - Recupera: `id`, `nome_contato`, `phone_1`, `phone_2`, `phone_3`.

3. **Z-API (envio de mensagens)**
   - `zapi_client.py` envia requisições HTTP para o endpoint:
     - `POST {ZAPI_INSTANCE}/message/send`
     - Payload: `{ "to": "<numero>", "message": "<texto>" }`
   - O request é protegido com **retry** (tenacity) e retorna sucesso/erro com status code.

4. **Orquestração**
   - `main.py`:
     - monta a mensagem usando `MESSAGE_TEMPLATE.format(nome_contato=...)`
     - coleta até 3 números válidos do contato
     - envia mensagem para cada número
     - registra logs estruturados (JSON)

---

## Pré-requisitos

- Conta e projeto no **Supabase**
- Tabela no Supabase criada com o schema abaixo
- Acesso a uma **instância Z-API** (para onde o código enviará o HTTP request)
- **Python 3.10+** instalado

---

## Configuração (.env)

Crie um arquivo `.env` com base em `.env.example`.

> **Importante:** o arquivo `.env` contém chaves/credenciais. **Não faça commit** dele no Git.

Exemplo (use valores fictícios):

```env
# Supabase
SUPABASE_URL=https://<seu-projeto>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<sua-service-role-key>
SUPABASE_CONTACTS_TABLE=contatos

# Z-API
ZAPI_INSTANCE=http://<ip-da-instancia>:8080
ZAPI_TOKEN=<seu-token-zapi>

# Mensagem (mantenha o placeholder {nome_contato})
MESSAGE_TEMPLATE=Olá, {nome_contato} tudo bem com você?

# Runtime (opcionais)
MAX_CONTACTS=0
SLEEP_BETWEEN_MESSAGES_SECONDS=2
```

---

## Setup do Banco de Dados (SQL)

Execute o arquivo `schema.sql` ou use o SQL abaixo para criar a tabela `public.contatos`:

```sql
create table if not exists public.contatos (
  id bigserial primary key,
  nome_contato text not null,
  phone_1 text,
  phone_2 text,
  phone_3 text,
  created_at timestamptz not null default now()
);

create index if not exists contatos_created_at_idx on public.contatos (created_at);
```

---

## Instalação e Execução

### 1) Instale dependências

```bash
pip install -r requirements.txt
```

### 2) Rode o projeto

```bash
python main.py
```

---

## Diferenciais Técnicos

- **Logs estruturados (JSON)** via `logging_config.py`, facilitando auditoria e debugging.
- **Validação de configuração**: `settings.py` impede execução sem credenciais necessárias.
- **Retry automático** nas chamadas HTTP da Z-API com tenacity (`zapi_client.py`).
- **Normalização de telefones** para evitar envio de valores inválidos (ignora campos vazios/sem dígitos).

---

## Observação sobre o endpoint da Z-API

O código usa por padrão:

- `POST {ZAPI_INSTANCE}/message/send`

Se sua instância exigir outro endpoint/payload, ajuste em `zapi_client.py`.


