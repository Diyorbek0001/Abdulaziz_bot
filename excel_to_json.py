import pandas as pd
import json

def excel_to_json(excel_path, json_path):
    df = pd.read_excel(excel_path)
    questions = []
    for _, row in df.iterrows():
        question = row.get('Test topshirig‘i')
        right = row.get('To‘g‘ri javob')
        wrongs = [row.get(col) for col in df.columns if 'Muqobil javob' in col and pd.notna(row.get(col))]
        # Only include non-empty strings
        wrongs = [str(opt) for opt in wrongs if isinstance(opt, str) and opt.strip()]
        if isinstance(question, str) and question.strip() and isinstance(right, str) and right.strip():
            questions.append({
                'question': question.strip(),
                'right': right.strip(),
                'wrongs': wrongs
            })
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(questions, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(questions)} questions to {json_path}")

if __name__ == '__main__':
    excel_to_json('Book3.xlsx', 'questions.json')
