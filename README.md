# 🏟️ RAG Arena: Benchmark de Estratégias de Embedding

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-green?logo=mongodb&logoColor=white)
![Voyage AI](https://img.shields.io/badge/Voyage%20AI-Embeddings-purple)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success)

Sistema completo de benchmark para comparar **3 abordagens de RAG** usando embeddings da Voyage AI e MongoDB Atlas Vector Search.

## 🎯 Objetivo

Demonstrar a superioridade dos **embeddings contextualizados** (voyage-context-3) em relação aos embeddings tradicionais (voyage-3-large) para documentação técnica complexa, gerando métricas quantificáveis para publicação no LinkedIn.

## 🛡️ Diferencial: Resiliência em Produção

Este projeto não é apenas um benchmark acadêmico - é um **sistema de produção robusto** que supera limitações reais de infraestrutura.

### O Desafio
A API gratuita da Voyage AI impõe limites estritos:
- **3 RPM** (Requests Per Minute)
- **10,000 TPM** (Tokens Per Minute)

Códigos tradicionais de RAG falham constantemente ao atingir esses limites.

### A Solução Implementada
Engenharia de software robusta com **3 camadas de resiliência**:

1. **🔄 Exponential Backoff Inteligente**
   - Retry automático com espera progressiva (30s → 60s → 120s)
   - Detecta erros de rate limit e aguarda o tempo necessário
   - Logs detalhados: `⏳ Rate limit hit. Waiting 60s...`

2. **📦 Smart Batching Dinâmico**
   - Reduz automaticamente o batch size quando atinge TPM limit
   - Começa com 128 chunks, ajusta para 1 se necessário
   - Garante que nenhuma requisição exceda o limite de tokens

3. **⏱️ Throttling Controlado**
   - Delay mandatório de 20s entre chamadas de API
   - Respeita o limite de 3 RPM sem falhas
   - Pipeline lento, mas **100% confiável**

### Resultado
✅ **Zero intervenção humana** - O pipeline roda do início ao fim  
✅ **Graceful degradation** - Ajusta performance sem quebrar  
✅ **Logs transparentes** - Você vê exatamente o que está acontecendo  

**Isso é engenharia de software real, não apenas código de tutorial.**

## 🏗️ Arquitetura

```
📦 voyage-mongo/
├── 📂 data/
│   ├── pdfs/                    # Documentos PDF para indexação
│   ├── queries.json             # Queries de avaliação
│   └── golden_chunks.json       # Mapeamento query → chunk correto
├── 📂 src/
│   ├── data_pipeline/           # Extração e chunking de PDFs
│   ├── rag_implementations/     # 3 abordagens RAG
│   ├── evaluation/              # Métricas (Recall, MRR, custo)
│   └── visualization/           # Gráficos profissionais
├── 📂 results/                  # Resultados e visualizações
├── run_arena.py                 # Script principal
└── README.md
```

## 🚀 Quick Start

### 1. Instalação

```bash
# Clone o repositório
cd voyage-mongo

# Criar ambiente virtual
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows

# Instalar dependências
pip install -r requirements.txt
```

### 2. Configuração

Copie `.env.example` para `.env` e configure suas credenciais:

```bash
cp .env.example .env
```

Edite `.env`:

```env
# Voyage AI API Key (obtenha em: https://www.voyageai.com/)
VOYAGE_API_KEY=sua_api_key_aqui

# MongoDB Atlas (opcional - usa fallback in-memory se não configurado)
MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/
MONGODB_DB_NAME=rag_arena
```

### 3. Preparar Dados

**Documentos PDF** já estão incluídos:
- ✅ Spring Boot Reference (18MB) - baixado automaticamente

**Queries de avaliação** já estão em `data/queries.json`:
- ✅ 7 queries sobre Spring Boot documentation

### 4. Executar Benchmark

```bash
# Executar todas as 3 abordagens
python run_arena.py

# Ou executar apenas uma abordagem
python run_arena.py --approaches baseline
python run_arena.py --approaches contextualized
python run_arena.py --approaches hybrid

# Customizar parâmetros
python run_arena.py --chunk-size 512 --chunk-overlap 50 --top-k 10
```

### 5. Visualizar Resultados

Após a execução, os resultados estarão em:

```
results/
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

## 📊 As 3 Abordagens

### 1️⃣ Baseline RAG
- **Modelo**: `voyage-3-large`
- **Estratégia**: Chunks isolados sem contexto
- **Vantagem**: Rápido e barato
- **Desvantagem**: Perde contexto global do documento

### 2️⃣ Contextualized RAG
- **Modelo**: `voyage-context-3`
- **Estratégia**: Chunks com contexto do documento completo
- **Vantagem**: Maior precisão em queries que exigem contexto
- **Desvantagem**: Mais lento e custoso

### 3️⃣ Hybrid RAG
- **Estratégia**: Baseline (top-20) + Contextualized (re-ranking top-5)
- **Vantagem**: Melhor custo-benefício
- **Desvantagem**: Complexidade adicional

## 📈 Métricas Avaliadas

| Métrica | Descrição |
|---------|-----------|
| **Recall@k** | Proporção de queries onde o chunk correto está no top-k |
| **MRR** | Mean Reciprocal Rank - média da posição recíproca |
| **NDCG@5** | Normalized Discounted Cumulative Gain |
| **Latência** | Tempo médio de query |
| **Custo** | Custo total de API (tokens × preço) |

## 🔧 Estrutura de Dados

### Queries (`data/queries.json`)

```json
{
  "queries": [
    {
      "id": "q1",
      "text": "Qual o parâmetro principal para configurar SCM?",
      "search_hint": "2.5.18 Source Control Management",
      "difficulty": "medium",
      "golden_chunk_id": "spring-boot-reference_chunk_42"
    }
  ]
}
```

### Golden Chunks (`data/golden_chunks.json`)

```json
{
  "golden_chunks": {
    "q1": "spring-boot-reference_chunk_42",
    "q2": "spring-boot-reference_chunk_87"
  }
}
```

## 🛠️ Ferramentas Auxiliares

### Identificar Golden Chunks

Use o script `find_golden_chunks.py` para encontrar os chunks corretos:

```bash
python find_golden_chunks.py --query "Qual o parâmetro principal para SCM?"
```

Isso mostrará os top-10 chunks mais relevantes para você escolher o correto.

## 📝 Workflow Completo

1. **Preparação**:
   - ✅ PDFs em `data/pdfs/`
   - ✅ Queries em `data/queries.json`
   - ⚠️ Identificar golden chunks (manual ou semi-automático)

2. **Execução**:
   ```bash
   python run_arena.py
   ```

3. **Análise**:
   - Revisar `results/metrics.json`
   - Analisar gráficos em `results/plots/`
   - Identificar queries onde contextualização ajudou

4. **LinkedIn Post**:
   - Usar gráficos de `results/plots/`
   - Citar métricas de `results/comparison.json`
   - Destacar melhoria percentual em Recall@5 e MRR

## 🎨 Visualizações Geradas

### 1. Recall@k Comparison
Gráfico de barras comparando Recall@1, @3, @5, @10

![Recall Comparison](assets/recall_comparison.png)

### 2. MRR Comparison
Gráfico de barras comparando Mean Reciprocal Rank

![MRR Comparison](assets/mrr_comparison.png)

### 3. Metrics Radar
Radar chart com múltiplas métricas

![Metrics Radar](assets/metrics_radar.png)

### 4. Cost vs Performance
Scatter plot mostrando trade-off custo × precisão

![Cost vs Performance](assets/cost_vs_performance.png)

### 5. Query Performance Heatmap
Heatmap mostrando rank do golden chunk por query

![Query Performance Heatmap](assets/query_performance_heatmap.png)

### 6. Difficulty Analysis
Heatmap mostrando performance por nível de dificuldade

![Difficulty Heatmap](assets/difficulty_heatmap.png)

## 💡 Dicas de Uso

### Melhorar Resultados

1. **Chunking Strategy**: Teste `semantic` vs `fixed` vs `contextual`
   ```python
   chunks = chunker.chunk_document(doc, strategy="semantic")
   ```

2. **Chunk Size**: Experimente diferentes tamanhos (256, 512, 1024 tokens)
   ```bash
   python run_arena.py --chunk-size 256
   ```

3. **Top-K**: Ajuste o número de resultados
   ```bash
   python run_arena.py --top-k 20
   ```

### Debugging

```bash
# Ver logs detalhados
python run_arena.py --verbose

# Pular indexação (usar vetores existentes)
python run_arena.py --skip-indexing

# Testar apenas uma abordagem
python run_arena.py --approaches baseline
```

## 📦 Dependências

- `pymongo[srv]` - MongoDB Atlas
- `voyageai` - Voyage AI embeddings
- `pymupdf` - PDF extraction
- `tiktoken` - Token counting
- `matplotlib` + `seaborn` - Visualizações
- `numpy` + `pandas` - Análise de dados

## 🤝 Contribuindo

Contribuições são muito bem-vindas! Este projeto está aberto para melhorias.

### Como Contribuir

1. Fork o repositório
2. Crie uma branch (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -am 'feat: adiciona nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

### Documentação para Contribuidores

- 📖 **[CONTRIBUTING.md](CONTRIBUTING.md)** - Guia completo de contribuição
- 🗺️ **[ROADMAP.md](ROADMAP.md)** - Plano de desenvolvimento futuro
- 📋 **[Issues](https://github.com/seu-usuario/voyage-mongo/issues)** - Veja o que precisa ser feito

### Áreas que Precisam de Ajuda

- 🔥 Cache de embeddings (SQLite/JSON)
- 🐳 Docker support
- 🧪 Testes unitários
- 📚 Documentação e tutoriais
- 🎨 Dashboard web

Veja o [ROADMAP.md](ROADMAP.md) para mais ideias!

## 📄 Licença

MIT License - veja LICENSE para detalhes

## 🙏 Agradecimentos

- **MongoDB** - Vector Search e inspiração do post
- **Voyage AI** - Embeddings contextualizados
- **Spring Boot Team** - Documentação de exemplo

## 📧 Contato

Para dúvidas ou sugestões, abra uma issue no GitHub!

---

**Desenvolvido com ❤️ para demonstrar o poder dos embeddings contextualizados**
