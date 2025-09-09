<p align="center">
  <a href="https://www.frameworksecurity.com" target="_blank">
    <img src="static/fws_logo.png" alt="Project Logo" height="220">
  </a>
</p>

<h1 align="center">
  <b>Textfiles Lookup API</b>
</h1>

<p align="center">
  A lightweight, stateless REST API built by Framework Security to provide AI-driven insight into the historical content within <a href="http://textfiles.com">Textfiles.com</a>.  
  <br />
  <a href="https://www.frameworksecurity.com"><strong>Visit Framework Security »</strong></a>
  <br />
  <br />
  <a href="https://github.com/Framework-Security/textfiles-lookup/issues">Report Bug</a>
  ·
  <a href="https://github.com/Framework-Security/textfiles-lookup/issues">Request Feature</a>
</p>

---

## 📖 About

The **Textfiles Lookup API** is an open-source project designed to bring modern AI capabilities to the classic archives of [Textfiles.com](http://textfiles.com).  
Using embeddings, the API makes decades of historical hacker, phreaker, and computing culture content **searchable and analyzable** in a modern context.  

Key features:
- 🔍 Search and query textfiles using semantic embeddings  
- ⚡ Fast, stateless REST API built with Flask  
- 📝 Generate PDF reports from retrieved content  
- 🛠️ Extendable for your own datasets and analysis  

---

## 🚀 Running Textfiles Lookup

The API uses an OpenAI [embedding model](https://platform.openai.com/docs/models/text-embedding-3-small) to process and index text content from Textfiles.com.

### Prerequisites
- Python 3.10+  
- [pip](https://pip.pypa.io/en/stable/)  
- An [OpenAI API key](https://platform.openai.com/)  

### Installation

```bash
git clone https://github.com/Framework-Security/textfiles-lookup.git
cd textfiles-lookup
python3 -m venv venv
source venv/bin/activate   # (On Windows use: venv\Scripts\activate)
pip install -r requirements.txt

