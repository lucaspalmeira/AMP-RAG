# GH32 pipeline integration

The original `lucaspalmeira/gh32` pipeline extracts GH32 accessions from
InterPro, enriches them through UniProt, calculates physicochemical descriptors
and optionally stores the result in MongoDB.

FunIn-RAG keeps that data flow, but changes the extraction contract:

- InterPro uses the `protein/reviewed` source database instead of the broader
  `protein/UniProt` source.
- UniProt enrichment repeats the `reviewed:true` filter before accepting a
  record.
- Fungi and bacteria are both included by default through taxonomy IDs `4751`
  and `2`.
- CLEAN/EC prediction is no longer a mandatory pipeline step. The reviewed
  UniProt EC annotations are stored directly, and future EC predictors can be
  added as optional enrichment stages.
- MongoDB is optional. The canonical local artifacts are JSONL, FASTA and a
  local vector index under `data/`.

Default InterPro entry:

- `IPR001362`: glycoside hydrolase family 32.
