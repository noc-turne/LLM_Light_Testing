from datetime import datetime
import pandas as pd
import os


def model_summary_table(
    eval_dict, save_path
):  # get the ealiest start time, the latest end time, total_prompt_num, total_decode_num, total_decode_speed for every model
    model_summary = {}

    for file, model_list in eval_dict.items():
        for record in model_list:
            model_name = record["model"]
            if record["start_time"] == -1:
                continue
            start_time = datetime.fromisoformat(record["start_time"])
            end_time = datetime.fromisoformat(record["end_time"])

            ttft_val = record.get('ttft', -1)
            tpot_val = record.get('tpot', -1)

            if model_name not in model_summary:
                model_summary[model_name] = {
                    "earliest_start": start_time,
                    "latest_end": end_time,
                    "total_prompt_num": record['prompt_token_len'],
                    "total_decode_num": record['decode_token_len'],
                    'latest_start': start_time,
                    'earliest_end': end_time,
                    "ttft_sum": ttft_val if ttft_val > 0 else 0,
                    "ttft_count": 1 if ttft_val > 0 else 0,
                    "tpot_sum": tpot_val if tpot_val > 0 else 0,
                    "tpot_count": 1 if tpot_val > 0 else 0,
                }
            else:
                model_summary[model_name]["earliest_start"] = min(
                    model_summary[model_name]["earliest_start"], start_time
                )
                model_summary[model_name]["latest_end"] = max(model_summary[model_name]["latest_end"], end_time)
                model_summary[model_name]['total_prompt_num'] += record['prompt_token_len']
                model_summary[model_name]['total_decode_num'] += record['decode_token_len']
                if ttft_val > 0:
                    model_summary[model_name]["ttft_sum"] += ttft_val
                    model_summary[model_name]["ttft_count"] += 1
                if tpot_val > 0:
                    model_summary[model_name]["tpot_sum"] += tpot_val
                    model_summary[model_name]["tpot_count"] += 1

    for model_name, summary_item in model_summary.items():
        summary_item['total_runtime'] = (summary_item['latest_end'] - summary_item['earliest_start']).total_seconds()
        summary_item['decode_speed'] = summary_item['total_decode_num'] / summary_item['total_runtime'] if summary_item[
            "total_runtime"] > 0 else -1
        total_tokens = summary_item['total_prompt_num'] + summary_item['total_decode_num']
        summary_item['total_tokens'] = total_tokens
        summary_item['throughput'] = total_tokens / summary_item['total_runtime'] if summary_item['total_runtime'] > 0 else -1
        summary_item['avg_ttft'] = summary_item['ttft_sum'] / summary_item['ttft_count'] if summary_item['ttft_count'] > 0 else -1
        summary_item['avg_tpot'] = summary_item['tpot_sum'] / summary_item['tpot_count'] if summary_item['tpot_count'] > 0 else -1

    data = []
    for model_name, summary_item in model_summary.items():
        data.append(
            {
                "Model": model_name,
                "Total Prompt Tokens": summary_item["total_prompt_num"],
                "Total Decode Tokens": summary_item["total_decode_num"],
                "Total Tokens": summary_item["total_tokens"],
                "Total Runtime (s)": round(summary_item["total_runtime"], 2),
                "Decode Speed (Tokens / s)": round(summary_item["decode_speed"], 2)
                if summary_item["decode_speed"] != -1 else -1,
                "Throughput (Tokens / s)": round(summary_item["throughput"], 2)
                if summary_item["throughput"] != -1 else -1,
                "Avg TTFT (s)": round(summary_item["avg_ttft"], 4)
                if summary_item["avg_ttft"] != -1 else -1,
                "Avg TPOT (s / Token)": round(summary_item["avg_tpot"], 6)
                if summary_item["avg_tpot"] != -1 else -1,
            }
        )

    df = pd.DataFrame(data)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"model_summary_table_{timestamp}.xlsx"
    output_file_path = os.path.join(save_path, file_name)

    df.to_excel(output_file_path, index=False)


def file_summary_table(eval_dict, save_path):
    data = []
    for prompt, entries in eval_dict.items():
        for entry in entries:
            prompt_token_len = entry['prompt_token_len']
            decode_token_len = entry['decode_token_len']
            total_tokens = (prompt_token_len + decode_token_len) if prompt_token_len >= 0 and decode_token_len >= 0 else -1
            elapsed = entry['elapsed_time']
            throughput = round(total_tokens / elapsed, 2) if total_tokens > 0 and elapsed > 0 else -1
            data.append(
                {
                    'Prompt': prompt,
                    'Model': entry['model'],
                    'Prompt Token Length': prompt_token_len,
                    'Decode Token Length': decode_token_len,
                    'Total Tokens': total_tokens,
                    'Elapsed Time(s)': elapsed,
                    'TTFT(s)': entry.get('ttft', -1),
                    'TPOT(s / Token)': entry.get('tpot', -1),
                }
            )

    df = pd.DataFrame(data)

    df['Decode Speed(Token / s)'] = df.apply(
        lambda row: round(row['Decode Token Length'] / row['Elapsed Time(s)'], 2)
        if row['Decode Token Length'] != -1 and row['Elapsed Time(s)'] > 0 else -1,
        axis=1
    )

    df['Throughput(Token / s)'] = df.apply(
        lambda row: round(row['Total Tokens'] / row['Elapsed Time(s)'], 2)
        if row['Total Tokens'] > 0 and row['Elapsed Time(s)'] > 0 else -1,
        axis=1
    )

    df['Elapsed Time(s)'] = df['Elapsed Time(s)'].apply(lambda x: round(x, 3) if x >= 0 else x)
    df['TTFT(s)'] = df['TTFT(s)'].apply(lambda x: round(x, 4) if x >= 0 else x)
    df['TPOT(s / Token)'] = df['TPOT(s / Token)'].apply(lambda x: round(x, 6) if x >= 0 else x)

    df_display = df.copy()
    df_display.loc[df_display.duplicated(subset=['Prompt']), 'Prompt'] = ''

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"file_summary_table_{timestamp}.xlsx"

    output_file_path = os.path.join(save_path, file_name)
    df_display.to_excel(output_file_path, index=False)


def response_summary_table(eval_dict, save_path):
    data = []
    for prompt, entries in eval_dict.items():
        for entry in entries:
            data.append(
                {
                    'Prompt': prompt,
                    'Model': entry['model'],
                    'Response': entry['response']['content']
                }
            )

    df = pd.DataFrame(data)

    df_display = df.copy()
    df_display.loc[df_display.duplicated(subset=['Prompt']), 'Prompt'] = ''

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"response_summary_table_{timestamp}.xlsx"

    output_file_path = os.path.join(save_path, file_name)
    df_display.to_excel(output_file_path, index=False)