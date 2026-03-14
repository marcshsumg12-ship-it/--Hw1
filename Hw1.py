import pandas as pd
from collections import Counter

def extract_network_to_excel(dat_file_path, excel_output_path):
    # 定義欄位名稱
    left_headers = [
        "Link ID", "Upstream Node", "Downstream Node", "Left Turn Bays", "Right Turn Bays",
        "Length (ft)", "Lanes", "Traffic Flow Model Type", "Free Flow Speed (mph)",
        "Speed Limit(mph)", "Max Service Flow (vphpl)", "Saturation Flow (vphpl)",
        "Link Type", "Grade percent"
    ]

    try:
        # 1. 讀取 .dat 檔案資料
        with open(dat_file_path, 'r') as f_in:
            first_line = f_in.readline().split()
            if not first_line: return
            
            num_nodes = int(first_line[1])
            num_links = int(first_line[2])
            
            # 跳過節點分區資料
            for _ in range(num_nodes):
                f_in.readline()

            links_raw_data = []
            for _ in range(num_links):
                line = f_in.readline().split()
                if line:
                    row = [int(x) if x.lstrip('-+').isdigit() else x for x in line]
                    links_raw_data.append(row)

        # --- 準備資料處理函式 ---
        def generate_star_df(data, sort_keys, is_forward=True):
            # A. 排序
            sorted_data = sorted(data, key=lambda x: (x[sort_keys[0]], x[sort_keys[1]]))
            
            # B. 統計 (Forward 用 Upstream[0], Backward 用 Downstream[1])
            target_col = 0 if is_forward else 1
            counts = Counter([row[target_col] for row in sorted_data])
            
            # C. 建立左側路段 DataFrame
            df_left = pd.DataFrame([ [i+1] + row for i, row in enumerate(sorted_data) ], columns=left_headers)
            
            # D. 建立右側統計 DataFrame
            summary_label = "Value" if is_forward else "Value"
            summary_data = {
                " ": ["" for _ in range(num_nodes)], # 空白間隔欄
                "Node No.": list(range(1, num_nodes + 1)),
                summary_label: [counts.get(n, 0) for n in range(1, num_nodes + 1)]
            }
            df_right = pd.DataFrame(summary_data)
            
            # E. 合併左右 (橫向拼接)
            return pd.concat([df_left, df_right], axis=1)

        # 2. 生成兩個工作表的 Data
        # Forward Star: 依 Upstream(0) -> Downstream(1) 排序
        df_forward = generate_star_df(links_raw_data, [0, 1], is_forward=True)
        
        # Backward Star: 依 Downstream(1) -> Upstream(0) 排序
        df_backward = generate_star_df(links_raw_data, [1, 0], is_forward=False)

        # 3. 輸出成 Excel 檔案
        with pd.ExcelWriter(excel_output_path, engine='openpyxl') as writer:
            df_forward.to_excel(writer, sheet_name='Forward Star', index=False)
            df_backward.to_excel(writer, sheet_name='Backward Star', index=False)

        print(f"成功！已產出 Excel 檔案：{excel_output_path}")
        print("工作表 1: Forward Star ")
        print("工作表 2: Backward Star ")

    except Exception as e:
        print(f"發生錯誤: {e}")

# 執行
extract_network_to_excel('Knoxville_network (1).dat', 'Hw1.xlsx')