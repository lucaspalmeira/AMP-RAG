# FunIn-RAG

**Retrieval-Augmented Generation aplicado a inulinases da família GH32**

O FunIn-RAG é um ambiente experimental para construir uma base de conhecimento
RAG sobre enzimas GH32, com foco em inulinases fúngicas e bacterianas.

O projeto integra o fluxo do pipeline GH32 original
([lucaspalmeira/gh32](https://github.com/lucaspalmeira/gh32)) em uma
arquitetura modular:

1. Extrai proteínas GH32 do InterPro.
2. Restringe a coleta a sequências revisadas (`reviewed` / Swiss-Prot).
3. Enriquece os registros com metadados do UniProt.
4. Calcula descritores físico-químicos simples.
5. Gera uma base de conhecimento local.
6. Cria um índice vetorial local.
7. Expõe busca e perguntas via CLI ou API.

Por padrão, a entrada InterPro é `IPR001362` e os táxons usados são:

- `2`: Bacteria
- `4751`: Fungi

Esses valores podem ser alterados por variável de ambiente, JSON de configuração
ou flags da CLI.

## Estrutura

```text
FunIn-RAG/
├── configs/
├── data/
│   ├── raw/
│   ├── processed/
│   └── vector_store/
├── docs/
├── funin_rag/
│   ├── api/
│   ├── embeddings/
│   ├── etl/
│   ├── rag/
│   └── vector_store/
├── models/
├── notebooks/
├── scripts/
└── tests/
```

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,mongo]"
```

MongoDB é opcional. A base principal do projeto é gravada em arquivos locais
sob `data/`.

## Pipeline

Executar extração, transformação, geração da base de conhecimento e indexação:

```bash
funin-rag run-pipeline
```

Execução curta para teste:

```bash
funin-rag run-pipeline --limit 10
```

Alterar escopo taxonômico:

```bash
funin-rag run-pipeline --taxonomy-id 2 --taxonomy-id 4751
```

Usar configuração JSON:

```bash
funin-rag --config configs/pipeline.example.json run-pipeline
```

Artefatos gerados:

- `data/raw/interpro_gh32_reviewed.jsonl`
- `data/raw/uniprot_gh32_reviewed.jsonl`
- `data/processed/gh32_records.jsonl`
- `data/processed/knowledge_base.jsonl`
- `data/processed/gh32_reviewed.fasta`
- `data/processed/summary.json`
- `data/vector_store/gh32_index.json`

## Consultas RAG

Busca vetorial:

```bash
funin-rag search "inulinases com pH ácido" --top-k 5
```

Pergunta com resposta extrativa:

```bash
funin-rag ask "Quais inulinases revisadas apresentam anotação de pH ácido?"
```

O gerador atual é extrativo: ele responde apenas com trechos recuperados da base
local. Isso mantém o comportamento auditável enquanto o projeto evolui para
LLMs ou pLMs externos.

## API

Subir o servidor:

```bash
funin-rag serve --host 127.0.0.1 --port 8000
```

Endpoints:

- `GET /health`
- `POST /search`
- `POST /ask`

Exemplo:

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Quais enzimas GH32 têm relação com BRENDA?", "top_k": 3}'
```

## Docker

```bash
docker compose up --build
```

O Compose inclui API e MongoDB. Para carregar os registros processados no Mongo:

```bash
funin-rag load-mongo
```

## Integração com o pipeline GH32

A integração está documentada em `docs/gh32_integration.md`.

Principais mudanças em relação ao pipeline original:

- InterPro usa `protein/reviewed` para coletar apenas proteínas revisadas.
- UniProt aplica novamente `reviewed:true` antes de aceitar o registro.
- O pipeline não depende de Docker nem MongoDB para produzir a base RAG.
- A etapa CLEAN/EC foi desacoplada; EC revisado do UniProt é preservado e
  preditores podem ser adicionados depois como enriquecimento opcional.

## Testes

```bash
pytest
```

## Fontes técnicas

- InterPro API: https://www.ebi.ac.uk/interpro/api/
- Documentação de download/API InterPro:
  https://interpro-documentation.readthedocs.io/en/latest/download.html
- Campos da API UniProt:
  https://rest.uniprot.org/configure/uniprotkb/result-fields

## Licença

MIT.
