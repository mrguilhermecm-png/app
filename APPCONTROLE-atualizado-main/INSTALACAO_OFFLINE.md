# 🖥️ GUIA DE INSTALAÇÃO OFFLINE - Budget Master

## ✅ Requisitos Necessários (Instalar no seu computador)

### 1️⃣ Python 3.8 ou superior
**Download:** https://www.python.org/downloads/
- Durante a instalação, marque "Add Python to PATH"

### 2️⃣ Node.js (versão 16 ou superior)
**Download:** https://nodejs.org/
- Baixe o instalador LTS (Long Term Support)

### 3️⃣ MongoDB Community Edition
**Download:** https://www.mongodb.com/try/download/community
- Instale com as configurações padrão
- MongoDB vai rodar automaticamente como serviço

---

## 📦 PASSO 1: Baixar o Projeto

1. Copie toda a pasta `/app` para o seu computador
2. Coloque em um local fácil, exemplo:
   - Windows: `C:\Projetos\budget-master`
   - Mac/Linux: `~/Projetos/budget-master`

---

## 🔧 PASSO 2: Instalar Dependências do Backend

Abra o terminal/prompt de comando na pasta do projeto:

```bash
# Navegar para a pasta backend
cd backend

# Instalar as bibliotecas Python necessárias
pip install fastapi uvicorn motor pydantic python-dotenv bcrypt pyjwt python-multipart
```

---

## 🎨 PASSO 3: Instalar Dependências do Frontend

```bash
# Voltar para a pasta principal
cd ..

# Navegar para a pasta frontend
cd frontend

# Instalar as bibliotecas JavaScript necessárias
npm install
```

---

## 🚀 PASSO 4: Rodar o Sistema

### Backend (API)
Abra um terminal e execute:

```bash
cd backend
python -m uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

✅ Backend rodando em: `http://localhost:8001`

### Frontend (Interface)
Abra OUTRO terminal e execute:

```bash
cd frontend
npm start
```

✅ Frontend abrirá automaticamente em: `http://localhost:3000`

---

## 📝 PASSO 5: Primeiro Acesso

1. O navegador abrirá automaticamente
2. Clique em **"Registrar"**
3. Crie um usuário Administrador:
   - Nome: `admin`
   - Senha: `admin123`
   - Função: **Administrador**
4. Faça login e comece a usar!

---

## 🛑 Parar o Sistema

- No terminal do backend: pressione `Ctrl + C`
- No terminal do frontend: pressione `Ctrl + C`

---

## 💡 Dicas

✅ **Tudo funciona 100% offline!** Não precisa de internet após instalar.

✅ **Seus dados ficam salvos** no MongoDB local do seu computador.

✅ **Para usar novamente:** Basta repetir o PASSO 4 (rodar backend e frontend).

✅ **Backup dos dados:**
```bash
# Fazer backup
mongodump --db test_database --out backup

# Restaurar backup
mongorestore --db test_database backup/test_database
```

---

## ❌ Problemas Comuns

### Erro: "Python não encontrado"
➡️ Reinstale o Python e marque "Add to PATH"

### Erro: "npm não encontrado"
➡️ Reinstale o Node.js

### Erro: "MongoDB connection failed"
➡️ Verifique se o MongoDB está rodando:
- Windows: Abra "Serviços" e procure por "MongoDB"
- Mac/Linux: `sudo systemctl status mongod`

### Porta 8001 ou 3000 já em uso
➡️ Feche outros programas ou mude a porta no comando:
```bash
# Backend em outra porta
uvicorn server:app --port 8002

# Frontend em outra porta  
PORT=3001 npm start
```

---

## 📞 Precisa de Ajuda?

Leia o arquivo `README_SIMPLES.md` para mais informações!
