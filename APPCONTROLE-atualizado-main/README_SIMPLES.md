# 💰 Budget Master - Sistema de Controle Financeiro

## 🎯 O Que É Este Sistema?

Um sistema simples para controlar:
- ✅ Despesas operacionais da empresa
- ✅ Ferramentas e equipamentos
- ✅ Gastos extras não planejados
- ✅ Relatórios em PDF e Excel

**100% EM PORTUGUÊS BRASILEIRO**
**100% OFFLINE - SEM INTERNET NECESSÁRIA**

---

## 🚀 Como Começar?

### 1. Instalação (primeira vez)
Siga o arquivo `INSTALACAO_OFFLINE.md` passo a passo.

### 2. Usar o Sistema (próximas vezes)
```bash
# Terminal 1: Backend
cd backend
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload

# Terminal 2: Frontend
cd frontend
npm start
```

### 3. Acessar
Abra seu navegador em: `http://localhost:3000`

---

## 📖 Como Usar o Sistema

### 👤 Criar Primeira Conta
1. Clique em "Registrar"
2. Escolha "Administrador" como função
3. Crie seu usuário e senha
4. Faça login

### 💵 Adicionar Despesa
1. Vá em "Despesas Operacionais"
2. Clique em "+ Adicionar Despesa"
3. Preencha: data, descrição, valor, responsável
4. Clique em "Adicionar"

### 🔧 Adicionar Ferramenta
1. Vá em "Ferramentas"
2. Clique em "+ Adicionar Ferramenta"
3. Preencha os dados
4. Clique em "Adicionar"

### 📊 Ver Relatórios
1. Vá em "Painel de Controle"
2. Veja gráficos e totais
3. Clique em "Exportar PDF" ou "Exportar Excel" em qualquer seção

---

## 🔐 Diferença entre Admin e Usuário

### 👨‍💼 Administrador PODE:
- ✅ Criar, editar e excluir TUDO
- ✅ Adicionar e remover ferramentas
- ✅ Mudar limites de gastos
- ✅ Ver tudo

### 👤 Usuário Normal PODE:
- ✅ Adicionar despesas
- ✅ Editar/excluir APENAS suas próprias despesas
- ✅ Ver ferramentas (mas não editar)
- ✅ Ver limites (mas não alterar)

---

## 📁 Estrutura do Projeto

```
budget-master/
├── backend/              # Servidor (Python)
│   ├── server.py        # Código principal da API
│   ├── requirements.txt # Bibliotecas necessárias
│   └── .env            # Configurações
│
├── frontend/            # Interface (React)
│   ├── src/
│   │   ├── App.js      # Código principal
│   │   └── App.css     # Estilos
│   ├── package.json    # Bibliotecas necessárias
│   └── .env           # Configurações
│
└── README_SIMPLES.md   # Este arquivo
```

---

## 🗄️ Onde Ficam os Dados?

Todos os dados ficam salvos no **MongoDB** do seu computador.

Localização padrão:
- Windows: `C:\Program Files\MongoDB\Server\data`
- Mac: `/usr/local/var/mongodb`
- Linux: `/var/lib/mongodb`

---

## 💾 Fazer Backup

```bash
# Salvar todos os dados
mongodump --db test_database --out C:\Backup\Budget

# Restaurar dados
mongorestore --db test_database C:\Backup\Budget\test_database
```

---

## 🔧 Configurações

### Backend (.env)
```
MONGO_URL=mongodb://localhost:27017
DB_NAME=test_database
JWT_SECRET=sua-chave-secreta
CORS_ORIGINS=*
```

### Frontend (.env)
```
REACT_APP_BACKEND_URL=http://localhost:8001
```

⚠️ **NÃO MEXA** nessas configurações a menos que saiba o que está fazendo!

---

## ❓ Perguntas Frequentes

### Preciso de internet?
❌ **NÃO!** Tudo funciona 100% offline.

### Os dados são seguros?
✅ **SIM!** Ficam apenas no seu computador.

### Posso usar em vários computadores?
✅ **SIM!** Basta copiar a pasta e instalar em cada um.

### Posso acessar de outro computador na rede?
✅ **SIM!** Troque `localhost` pelo IP do computador onde está rodando.

### Funciona no celular?
✅ **SIM!** O design é responsivo. Acesse pelo navegador do celular usando o IP do computador.

---

## 🎓 Para Iniciantes

### O que é Backend?
É o "cérebro" do sistema. Processa os dados e conversa com o banco de dados.

### O que é Frontend?
É a "cara" do sistema. A interface bonita que você vê e usa.

### O que é MongoDB?
É o "arquivo" onde todos os dados ficam salvos.

### O que é Terminal/Prompt?
- Windows: Pressione `Win + R`, digite `cmd` e aperte Enter
- Mac: Procure por "Terminal" no Spotlight
- Linux: Pressione `Ctrl + Alt + T`

---

## 🎨 Personalizações Simples

### Mudar cores do sistema
Edite o arquivo `frontend/src/App.css`

### Mudar nome do sistema
Edite a linha no `frontend/src/App.js`:
```javascript
<h1>Controle Interno</h1>  // Mude aqui
```

### Mudar limites padrão
Edite o arquivo `backend/server.py`, procure por:
```python
weekly_expense_limit: float = 10000.0  # Mude aqui
monthly_additional_expense_limit: float = 5000.0  # Mude aqui
```

---

## 🆘 Suporte

Se tiver problemas:
1. Leia o arquivo `INSTALACAO_OFFLINE.md`
2. Verifique se MongoDB, Python e Node.js estão instalados
3. Verifique se os dois terminais (backend e frontend) estão rodando
4. Veja a seção "Problemas Comuns" no arquivo de instalação

---

**Feito com ❤️ para ser simples e funcionar offline!**
