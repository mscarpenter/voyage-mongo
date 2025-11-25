# 🚀 Quick Start Guide - RAG Arena

## Passo a Passo Rápido

### 1. Instalar Dependências

```bash
cd voyage-mongo

# Criar ambiente virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac

# Instalar dependências
pip install -r requirements.txt
```

### 2. Configurar API Key

Sua API key já está configurada em `.env`:
```
VOYAGE_API_KEY=pa-OOHzrtna_NcwqXK2PgNRQx7289R8au3GkTyETpNgTHa
```

✅ MongoDB Atlas é **opcional** - o sistema usa fallback in-memory se não configurado.

### 3. Identificar Golden Chunks (IMPORTANTE!)

Antes de rodar o benchmark, você precisa identificar os "golden chunks" (chunks que contêm as respostas corretas):

```bash
# Modo interativo - processa todas as 7 queries
python find_golden_chunks.py --interactive
```

**Como funciona:**
1. Para cada query, o script mostra os top-10 chunks mais relevantes
2. Você lê cada chunk e decide se contém a resposta correta
3. Responde `y` (sim), `n` (não) ou `q` (sair)
4. Os golden chunks são salvos em `data/golden_chunks.json`

**Dica**: Use o `search_hint` de cada query para facilitar a identificação!

├── metrics.json              # Métricas detalhadas
├── costs.json                # Custos de API
├── comparison.json           # Comparação entre abordagens
└── plots/                    # Gráficos PNG
    ├── recall_comparison.png
    ├── mrr_comparison.png
    ├── metrics_radar.png
    ├── cost_vs_performance.png
    └── query_performance_heatmap.png
```

Abra os gráficos para ver os resultados visuais!

### 6. Criar Post do LinkedIn

1. Abra `LINKEDIN_POST_TEMPLATE.md`
2. Escolha uma das 4 versões de post
3. Substitua `[SEU_VALOR]` com dados reais de `results/metrics.json`
4. Anexe os gráficos de `results/plots/`
5. Publique! 🚀

---

## 🔧 Troubleshooting

### Erro: "Voyage AI API key not provided"
- Verifique se `.env` existe e contém `VOYAGE_API_KEY`
- Rode: `source .env` (Linux) ou reinicie o terminal

### Erro: "No PDF files found"
- Verifique se `data/pdfs/spring-boot-reference.pdf` existe
- Se não, o download automático pode ter falhado
- Baixe manualmente: https://docs.spring.io/spring-boot/docs/3.2.5/reference/pdf/spring-boot-reference.pdf

### Erro: "MongoDB connection failed"
- **Isso é normal!** O sistema usa fallback in-memory
- Se quiser usar MongoDB Atlas, configure `MONGODB_URI` no `.env`

### Resultados ruins (Recall muito baixo)
- **Causa**: Golden chunks não foram identificados corretamente
- **Solução**: Rode `python find_golden_chunks.py --interactive` novamente
- Leia os chunks com atenção e escolha o que realmente responde a query

### Processo muito lento
- **Causa**: Muitos chunks (PDF muito grande)
- **Solução**: Teste com menos chunks primeiro:
  ```python
  # Em run_arena.py, linha ~90
  all_chunks = all_chunks[:100]  # Testar com 100 chunks
  ```

---

## 📊 Interpretando os Resultados

### Recall@k
- **O que é**: % de queries onde o chunk correto está no top-k
- **Bom**: > 0.7 (70%)
- **Excelente**: > 0.9 (90%)

### MRR (Mean Reciprocal Rank)
- **O que é**: Média da posição recíproca (1/rank)
- **Bom**: > 0.6
- **Excelente**: > 0.8

### Comparação Esperada
- **Contextualizado** deve superar **Baseline** em 15-30%
- **Híbrido** deve ficar entre os dois, com melhor custo-benefício

Se os resultados não batem, revise os golden chunks!

---

## 🎯 Próximos Passos

1. ✅ Executar benchmark
2. ✅ Analisar resultados
3. ✅ Gerar gráficos
4. 📝 Escrever post do LinkedIn
5. 🚀 Publicar e marcar @MongoDB e @VoyageAI
6. 💬 Engajar com comentários

**Boa sorte!** 🔥
