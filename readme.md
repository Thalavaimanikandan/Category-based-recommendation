# 🧠 AI Post Classifier API

This project is an intelligent content classification system that detects the **category of a post** and flags whether the post is **NSFW (Not Safe for Work)** using both **text** and **image** inputs.

It is designed as a **Flask API** and integrates lightweight AI models for fast and local inference.

---

## 🚀 Features

- 🔤 **Text Classification** using **TinyLLaMA**
  - Categorizes user-generated posts into meaningful categories
  - Detects NSFW content from text (e.g., abusive, adult language)
  
- 🖼️ **Image NSFW Detection** using **FalconsAI model**
  - Flags adult or unsafe images
  
- 🌐 **REST API with Flask**
  - Simple API endpoints to accept input and return predictions

---

## 🧱 Tech Stack

| Component       | Details                                   |
|----------------|--------------------------------------------|
| **Backend API** | Python with Flask                         |
| **Text Model**  | TinyLLaMA (LLM via `llama-cpp-python`)    |
| **Image Model** | FalconsAI NSFW detection (open-source)    |
| **Input Types** | Text and Image                             |

---

## 🛠 Installation

1. **Clone the repo**
  