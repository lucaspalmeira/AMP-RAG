# FunIn-RAG  
**Retrieval-Augmented Generation aplicado a inulinases (família GH32)**

## Visão Geral

O **FunIn-RAG** é um projeto de estudo que tem como objetivo explorar o uso de **Retrieval-Augmented Generation (RAG)** aplicado à análise de enzimas da família **GH32 (inulinases)**, incluindo tanto enzimas **fúngicas quanto bacterianas**.

A proposta é integrar **engenharia de dados**, **machine learning** e **modelos de linguagem (LLMs e pLMs)** para construir um sistema capaz de:

- Recuperar informações relevantes sobre sequências e propriedades de inulinases
- Gerar respostas contextualizadas com base em dados biológicos reais
- Apoiar análises funcionais e estruturais de enzimas

Este projeto não é um produto final, mas sim um **ambiente experimental para aprendizado e prototipagem**.

---

## Objetivos

- Construir um pipeline completo de **RAG para bioinformática**
- Integrar dados de sequências, anotações e propriedades enzimáticas
- Explorar o uso de:
  - LLMs para geração de respostas
  - pLMs (Protein Language Models) para embeddings biológicos
- Criar uma base reutilizável para projetos futuros em:
  - Engenharia de proteínas
  - Biocatálise
  - Bioinformática aplicada com IA

---

## Conceito: RAG aplicado a proteínas

O projeto utiliza a arquitetura de **Retrieval-Augmented Generation**, onde:

1. Dados biológicos são processados e armazenados (ETL)
2. Informações relevantes são recuperadas via busca vetorial
3. Um modelo de linguagem gera respostas baseadas no contexto recuperado

Fluxo simplificado:

```
[Data Sources] → [ETL Pipeline] → [Database / Vector Store]
                                      ↓
                                 [Retriever]
                                      ↓
                                    [LLM]
                                      ↓
                                  [Resposta]
```

---

## Fonte de Dados

O projeto se baseia em:

- Pipeline existente:  
  https://github.com/lucaspalmeira/gh32  
- Bancos públicos (potenciais):
  - UniProt
  - Interpro
  - BRENDA
  - CAZy

---

## Tecnologias Utilizadas (ou planejadas)

### Engenharia de Dados
- Python
- Pandas / Polars
- Apache Airflow (planejado)
- ETL customizado para dados biológicos

### Armazenamento
- MongoDB *(principal candidato)*
- PostgreSQL *(alternativa relacional)*
- Armazenamento híbrido (metadados + embeddings)

### Busca Vetorial
- FAISS
- ChromaDB
- Weaviate *(opcional)*

### Machine Learning
- Scikit-learn
- PyTorch
- Feature engineering baseado em:
  - Sequência
  - Estrutura
  - Dinâmica molecular (futuro)

### Protein Language Models (pLMs)
- ESM-2 / ESM-3
- ProtBERT
- Outros embeddings de sequência

### LLMs (RAG)
- Open-source LLMs (ex: LLaMA, Mistral)
- APIs externas (opcional)
- Frameworks:
  - LangChain
  - LlamaIndex

---

## Funcionalidades Planejadas

- [ ] Integração de dados GH32 (fungos + bactérias)
- [ ] Geração de embeddings de proteínas
- [ ] Indexação vetorial
- [ ] Pipeline RAG funcional
- [ ] Query em linguagem natural, ex:
  - "Quais inulinases são estáveis em pH ácido?"
  - "Existe relação entre estrutura e temperatura ótima?"
- [ ] Sistema de avaliação de respostas (RAG evaluation)

---

## Estrutura do Projeto (proposta)


```
FunIn-RAG/
│
├── data/
│   ├── raw/
│   ├── processed/
│
├── etl/
│   ├── extract/
│   ├── transform/
│   ├── load/
│
├── embeddings/
│
├── vector_store/
│
├── rag/
│   ├── retriever/
│   ├── generator/
│
├── models/
│
├── notebooks/
│
├── api/
│
└── README.md
```

---

## Possíveis Expansões

- Integração com dados de **dinâmica molecular (MD)**
- Predição de:
  - Km, Kcat, eficiência catalítica
  - Temperatura e pH ótimos
- Uso de RAG para:
  - Design de enzimas
  - Engenharia de proteínas guiada por IA
- Fine-tuning de LLMs com dados específicos de GH32

---

Este projeto é voltado para:

- Estudo
- Experimentação
- Prototipagem

Não deve ser considerado um sistema validado para uso científico ou industrial sem validação rigorosa.

---

## Licença

Este projeto está licenciado sob a **MIT License**.
