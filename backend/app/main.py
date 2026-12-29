from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from . import store
from .evaluator import evaluate
from .schemas import DatasetCreate, ExampleIn, EvaluateIn, RunCreate

@asynccontextmanager
async def lifespan(app: FastAPI):
    store.init_db()
    yield

app = FastAPI(title="OpenEval API", version="0.1.0", description="Open-source evaluation infrastructure for AI applications.", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
def health(): return {"status": "ok", "service": "openeval"}

@app.post("/datasets", status_code=201)
def create_dataset(payload: DatasetCreate): return store.add_dataset(payload.name, payload.description)

@app.get("/datasets")
def datasets(): return store.list_datasets()

@app.get("/datasets/{dataset_id}")
def dataset(dataset_id: int):
    item = store.get_dataset(dataset_id)
    if not item: raise HTTPException(404, "Dataset not found")
    return item

@app.post("/datasets/{dataset_id}/examples", status_code=201)
def create_example(dataset_id: int, payload: ExampleIn):
    if not store.get_dataset(dataset_id): raise HTTPException(404, "Dataset not found")
    example_id = store.add_example(dataset_id, payload)
    return {"id": example_id, "dataset_id": dataset_id}

@app.post("/evaluate")
def evaluate_one(payload: EvaluateIn): return evaluate(payload)

@app.post("/runs", status_code=201)
def create_run(payload: RunCreate):
    dataset = store.get_dataset(payload.dataset_id)
    if not dataset: raise HTTPException(404, "Dataset not found")
    examples = dataset["examples"]
    if not examples: raise HTTPException(400, "Dataset has no examples")
    if len(payload.outputs) != len(examples): raise HTTPException(422, "outputs must contain exactly one response per dataset example, in dataset order")
    results = []
    for example, actual in zip(examples, payload.outputs):
        result = evaluate(EvaluateIn(prompt=example["prompt"], expected=example["expected"], actual=actual, required_terms=example["required_terms"], reference_context=example["reference_context"]))
        results.append({"example_id": example["id"], "prompt": example["prompt"], "actual": actual, **result})
    score = round(sum(x["overall_score"] for x in results) / len(results), 4)
    run_id = store.add_run(payload.dataset_id, payload.model_name, score, len(results), results)
    return {"id": run_id, "dataset_id": payload.dataset_id, "model_name": payload.model_name, "overall_score": score, "example_count": len(results), "results": results}

@app.get("/runs")
def runs(): return store.list_runs()

@app.get("/runs/{run_id}")
def run(run_id: int):
    item = store.get_run(run_id)
    if not item: raise HTTPException(404, "Run not found")
    return item
