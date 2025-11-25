# 🗺️ Roadmap - RAG Arena

Este documento descreve o plano de desenvolvimento futuro do RAG Arena.

## ✅ Fase 1: MVP (Concluído)

- [x] Pipeline completo de benchmark
- [x] 3 abordagens de RAG (Baseline, Contextualizado, Híbrido)
- [x] Integração com Voyage AI
- [x] MongoDB Atlas Vector Search
- [x] Métricas de avaliação (Recall, MRR, NDCG)
- [x] Visualizações profissionais
- [x] Sistema de resiliência (Exponential Backoff, Smart Batching, Throttling)
- [x] Documentação completa

## 🚧 Fase 2: Otimização e Cache (Em Planejamento)

### 2.1 Cache de Embeddings
**Prioridade**: Alta  
**Estimativa**: 1-2 semanas

- [ ] Implementar cache local em SQLite
- [ ] Hash de chunks para detectar duplicatas
- [ ] CLI para limpar cache
- [ ] Estatísticas de cache hit/miss

**Benefício**: Reduzir custos de API em 70-90% em execuções repetidas

### 2.2 Interface CLI Melhorada
**Prioridade**: Média  
**Estimativa**: 1 semana

- [ ] Argparse completo para todas as configurações
- [ ] Modo interativo para configuração
- [ ] Validação de inputs
- [ ] Help messages detalhados

**Benefício**: Melhor experiência do usuário

### 2.3 Otimização de Performance
**Prioridade**: Média  
**Estimativa**: 2 semanas

- [ ] Paralelização de embedding (quando possível)
- [ ] Async I/O para MongoDB
- [ ] Batch processing otimizado
- [ ] Profiling e identificação de gargalos

**Benefício**: Reduzir tempo de execução em 30-50%

## 🔮 Fase 3: Expansão de Features (Futuro)

### 3.1 Docker Support
**Prioridade**: Alta  
**Estimativa**: 1 semana

- [ ] Dockerfile multi-stage
- [ ] Docker Compose com MongoDB local
- [ ] Scripts de setup automatizado
- [ ] Documentação de uso com Docker

**Benefício**: Facilitar onboarding de novos usuários

### 3.2 Suporte para Múltiplos Modelos
**Prioridade**: Alta  
**Estimativa**: 2-3 semanas

- [ ] OpenAI embeddings (text-embedding-3-small, text-embedding-3-large)
- [ ] Cohere embeddings (embed-english-v3.0)
- [ ] HuggingFace embeddings (sentence-transformers)
- [ ] Comparação entre modelos

**Benefício**: Benchmark mais abrangente

### 3.3 Suporte para Múltiplos Vector Stores
**Prioridade**: Média  
**Estimativa**: 3-4 semanas

- [ ] Pinecone
- [ ] Weaviate
- [ ] Qdrant
- [ ] ChromaDB
- [ ] Comparação de performance

**Benefício**: Flexibilidade de infraestrutura

### 3.4 Dashboard Web
**Prioridade**: Baixa  
**Estimativa**: 4-6 semanas

- [ ] Interface web com Streamlit ou Gradio
- [ ] Upload de PDFs via interface
- [ ] Visualização de resultados em tempo real
- [ ] Comparação interativa de abordagens
- [ ] Export de relatórios

**Benefício**: Acessibilidade para não-desenvolvedores

## 🎯 Fase 4: Datasets e Benchmarks Públicos (Futuro)

### 4.1 Integração com Datasets Públicos
**Prioridade**: Alta  
**Estimativa**: 3-4 semanas

- [ ] BEIR benchmark
- [ ] MS MARCO
- [ ] Natural Questions
- [ ] HotpotQA
- [ ] Comparação com state-of-the-art

**Benefício**: Validação científica dos resultados

### 4.2 Publicação de Resultados
**Prioridade**: Média  
**Estimativa**: 2-3 semanas

- [ ] Paper técnico (arXiv)
- [ ] Blog post detalhado (Medium/Dev.to)
- [ ] Apresentação em meetups
- [ ] Vídeo tutorial (YouTube)

**Benefício**: Visibilidade e credibilidade

## 🔧 Fase 5: Qualidade e Manutenção (Contínuo)

### 5.1 Testes
**Prioridade**: Alta  
**Estimativa**: Contínuo

- [ ] Aumentar cobertura de testes para 80%+
- [ ] Testes de integração
- [ ] Testes de performance
- [ ] Testes de resiliência

### 5.2 Documentação
**Prioridade**: Alta  
**Estimativa**: Contínuo

- [ ] Tutoriais passo-a-passo
- [ ] Exemplos de uso avançado
- [ ] FAQ
- [ ] Troubleshooting guide

### 5.3 CI/CD
**Prioridade**: Média  
**Estimativa**: 1-2 semanas

- [ ] Automated testing no GitHub Actions
- [ ] Code coverage reports
- [ ] Automated releases
- [ ] Changelog automático

## 💡 Ideias para Contribuição da Comunidade

Estas são ideias que a comunidade pode implementar:

- [ ] Suporte para outros formatos (DOCX, HTML, Markdown)
- [ ] Chunking strategies avançadas (semantic, sliding window)
- [ ] Métricas adicionais (F1, Precision, Recall por categoria)
- [ ] Suporte para multilingual embeddings
- [ ] Integração com LangChain
- [ ] Integração com LlamaIndex
- [ ] Suporte para re-ranking models (Cohere Rerank, Cross-Encoder)
- [ ] A/B testing framework
- [ ] Cost optimization strategies
- [ ] Monitoring e observabilidade (Prometheus, Grafana)

## 📊 Métricas de Sucesso

### Curto Prazo (3 meses)
- [ ] 100+ stars no GitHub
- [ ] 10+ contribuidores
- [ ] 5+ issues resolvidas
- [ ] 1000+ downloads

### Médio Prazo (6 meses)
- [ ] 500+ stars no GitHub
- [ ] 25+ contribuidores
- [ ] Paper publicado
- [ ] Apresentação em conferência

### Longo Prazo (1 ano)
- [ ] 1000+ stars no GitHub
- [ ] 50+ contribuidores
- [ ] Usado em produção por empresas
- [ ] Citado em papers acadêmicos

## 🤝 Como Contribuir

Veja [CONTRIBUTING.md](CONTRIBUTING.md) para detalhes sobre como contribuir com o roadmap.

Se você tem interesse em trabalhar em algum item específico:
1. Comente na issue correspondente (ou crie uma)
2. Aguarde aprovação dos mantenedores
3. Faça um fork e comece a trabalhar!

---

**Última atualização**: 2025-11-25  
**Próxima revisão**: 2025-12-25
