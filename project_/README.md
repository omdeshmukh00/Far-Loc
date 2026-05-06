# FaR-Loc: Project-Level Fault Localization Framework & Dashboard

This project implements **FaR-Loc** (arXiv:2509.20552) as a full-stack Python framework with a real-time web demonstration.

## Demo Video / Web Dashboard
The project includes a Flask-based web dashboard to visualize the localization pipeline in real-time.

1.  **Launch Web Server**:
    ```bash
    cd web
    python app.py
    ```
2.  **Access Dashboard**: `http://localhost:5000`

## System Components
-   **Method-Level Fault Localization**: Using **UniXcoder** (with AST structural knowledge) to embed your source code.
-   **Functionality Aware Extraction**: LLM-driven identification of *logic* failures from raw crash logs.
-   **Live Monitoring**: Automatically triggers re-ranking when errors appear in `app.log`.
-   **Interactive Dashboard**:
    -   Displays live error logs.
    -   Shows LLM-extracted functionality query (Step 1).
    -   Visualizes ranked suspicious methods with "high probability" indicators (Steps 2 & 3).

## Setup
1.  **Install requirements**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Initialize DB**:
    Run `python main.py --code ./demo_src --log ./app.log` to build the initial UniXcoder index of the included dummy authentication service.

## Key Improvements
- **UniXcoder Integration**: Leverages Abstract Syntax Trees (ASTs) for better code understanding across complex projects.
- **Noise Reduction**: Functionality queries strip out irrelevant/noisy information from raw stack traces (e.g., test helpers, third-party libraries).
- **Reduced Hallucination**: RAG grounding and filtered search space minimize LLM reasoning errors.

## Project Structure
- `main.py`: Orchestrates the indexing, retrieval, and localization stages.
- `data_ingestion/`: Tools for parsing Python code into methods and extracting functionality logs.
- `retrieval/`: Manages the FAISS vector database using UniXcoder embeddings.
- `models/`: LLM-based re-ranking module to assess the validity of candidate methods.
- `realtime/`: Lightweight monitor to trigger the localization pipeline on log updates.

## Setup
1.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Run the system**:
    ```bash
    python main.py --code ./your_src_dir --log ./app.log
    ```

## Step-by-Step implementation details
1.  **Embedding**: We use CodeBERT from Microsoft because it is pre-trained on code-natural language pairs, making it ideal for mapping error messages (natural language) to code (programming language).
2.  **Indexing**: FAISS provides efficient search even for millions of code snippets.
3.  **Monitoring**: The realtime module uses file metadata (last modification time) to trigger searches, making it lightweight for production environments.
4.  **Localisation**: By concatenating both log and code features, the model learns the non-linear relationship between specific error patterns and faulty code logic.
