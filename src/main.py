import json
from pathlib import Path
from src.workflow import build_copilot_graph

def main():
    app = build_copilot_graph()
    question = "Which regions and product categories are driving our completed revenue, and where should we focus next quarter?"

    print(f"Question: {question}\n")
    final_state = {"user_question": question, "retry_count": 0}

    for event in app.stream(final_state, stream_mode="updates"):
        for node_name, updates in event.items():
            print(f"-> Executed agent/node: [{node_name}]")
            final_state.update(updates)

    if final_state.get("sql_error"):
        print(f"\nFailed after retries: {final_state['sql_error']}")
        return

    out_dir = Path("outputs/memos")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / "latest_memo.json"
    out_file.write_text(json.dumps(final_state, indent=2), encoding="utf-8")

    memo = final_state["executive_memo"]
    print(f"\nHeadline: {memo['headline']}")
    print("Key Findings:")
    for item in memo["key_findings"]:
        print(f"  - {item}")
    print(f"\nSaved full output to: {out_file}")

if __name__ == "__main__":
    main()