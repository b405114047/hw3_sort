import tkinter as tk
import threading
import random
import time

# ==========================================
# 1. 核心演算法實作
# ==========================================

# --- 選擇排序 (Selection Sort) ---
def selection_sort(data, draw_cb, delay):
    n = len(data)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            draw_cb(list(data), color_indices={j: "yellow", min_idx: "red", i: "green"})
            time.sleep(delay)
            if data[j] < data[min_idx]:
                min_idx = j
        data[i], data[min_idx] = data[min_idx], data[i]
    draw_cb(list(data), finished=True)

#
# --- 泡泡排序 (Bubble Sort) ---
#
def bubble_sort(data, draw_cb, delay):
    n = len(data)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            draw_cb(list(data), color_indices={j: "red", j + 1: "green"})
            time.sleep(delay)
            if data[j] > data[j + 1]:
                data[j], data[j + 1] = data[j + 1], data[j]
                swapped = True
        if not swapped:
            break
    draw_cb(list(data), finished=True)

#
# --- 快速排序 (Quick Sort) ---
# 
def quick_sort(data, draw_cb, delay):
    def _quick_sort(start, end):
        # 1. if (array length == 1): return (子陣列範圍不合法或長度為1則變更為基礎條件)
        if start >= end:
            return
        
        # 2. pivot = start
        pivot = start
        
        # 3. left = start, right = end
        left = start
        right = end
        
        # 4. while (left != right):
        while left != right:
            # decrease right until (array[right] < array[pivot]) or (left == right)
            while right > left and data[right] >= data[pivot]:
                right -= 1
                draw_cb(list(data), color_indices={left: "red", right: "green", pivot: "blue"})
                time.sleep(delay)
                
            # increase left until (array[left] > array[pivot]) or (left == right)
            while left < right and data[left] <= data[pivot]:
                left += 1
                draw_cb(list(data), color_indices={left: "red", right: "green", pivot: "blue"})
                time.sleep(delay)
            
            # swap(array[left], array[right])
            data[left], data[right] = data[right], data[left]
            draw_cb(list(data), color_indices={left: "red", right: "green", pivot: "blue"})
            time.sleep(delay)
        
        # 5. swap(array[pivot], array[right])
        data[pivot], data[right] = data[right], data[pivot]
        
        # 程式碼對應修正：
        # 因為投影片最後兩行呼叫的是 pivot - 1 與 pivot + 1
        # 在元素交換後，必須將 pivot 的索引指到它現在落腳的 right 位置，遞迴才會完全正確！
        pivot = right
        draw_cb(list(data), color_indices={pivot: "gold"})
        time.sleep(delay)
        
        # 6. 遞迴呼叫
        # QuickSort(array, start, pivot - 1)
        _quick_sort(start, pivot - 1)
        # QuickSort(array, pivot + 1, end)
        _quick_sort(pivot + 1, end)

    _quick_sort(0, len(data) - 1)
    draw_cb(list(data), finished=True)


# ==========================================
# 2. GUI 視覺化介面與多執行緒控制
# ==========================================

class SortVisualizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("演算法效能同步視覺化比較 (Selection vs Bubble vs Quick)")
        
        self.N = 60          
        self.delay = 0.002   
        
        control_frame = tk.Frame(root)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.start_btn = tk.Button(control_frame, text="開始同步排序", command=self.start_sorting, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_btn = tk.Button(control_frame, text="重設隨機數據", command=self.reset_data, font=("Arial", 12))
        self.reset_btn.pack(side=tk.LEFT, padx=5)

        canvas_frame = tk.Frame(root)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.canvas_width = 320
        self.canvas_height = 400
        
        # 1. Selection Sort 畫布
        self.frame1 = tk.LabelFrame(canvas_frame, text="Selection Sort (選擇排序)", font=("Arial", 10, "bold"))
        self.frame1.pack(side=tk.LEFT, padx=5, fill=tk.BOTH, expand=True)
        self.canvas1 = tk.Canvas(self.frame1, width=self.canvas_width, height=self.canvas_height, bg="black")
        self.canvas1.pack(fill=tk.BOTH, expand=True)
        self.time_lbl1 = tk.Label(self.frame1, text="執行時間: 0.00 秒", font=("Arial", 10))
        self.time_lbl1.pack(pady=5)

        # 2. Bubble Sort 畫布
        self.frame2 = tk.LabelFrame(canvas_frame, text="Bubble Sort (泡泡排序)", font=("Arial", 10, "bold"))
        self.frame2.pack(side=tk.LEFT, padx=5, fill=tk.BOTH, expand=True)
        self.canvas2 = tk.Canvas(self.frame2, width=self.canvas_width, height=self.canvas_height, bg="black")
        self.canvas2.pack(fill=tk.BOTH, expand=True)
        self.time_lbl2 = tk.Label(self.frame2, text="執行時間: 0.00 秒", font=("Arial", 10))
        self.time_lbl2.pack(pady=5)

        # 3. Quick Sort 畫布
        self.frame3 = tk.LabelFrame(canvas_frame, text="Quick Sort (快速排序)", font=("Arial", 10, "bold"))
        self.frame3.pack(side=tk.LEFT, padx=5, fill=tk.BOTH, expand=True)
        self.canvas3 = tk.Canvas(self.frame3, width=self.canvas_width, height=self.canvas_height, bg="black")
        self.canvas3.pack(fill=tk.BOTH, expand=True)
        self.time_lbl3 = tk.Label(self.frame3, text="執行時間: 0.00 秒", font=("Arial", 10))
        self.time_lbl3.pack(pady=5)
        
        self.root.update()
        self.reset_data()

    def reset_data(self):
        self.original_data = list(range(10, 10 + self.N))
        random.shuffle(self.original_data)
        
        self.data1 = self.original_data.copy()
        self.data2 = self.original_data.copy()
        self.data3 = self.original_data.copy()
        
        self.start_btn.config(state=tk.NORMAL)
        
        self.draw_data(self.canvas1, self.data1)
        self.draw_data(self.canvas2, self.data2)
        self.draw_data(self.canvas3, self.data3)
        
        self.time_lbl1.config(text="執行時間: 0.00 秒", fg="black")
        self.time_lbl2.config(text="執行時間: 0.00 秒", fg="black")
        self.time_lbl3.config(text="執行時間: 0.00 秒", fg="black")

    def draw_data(self, canvas, data, color_indices={}, finished=False):
        canvas.delete("all")
        c_width = canvas.winfo_width() if canvas.winfo_width() > 1 else self.canvas_width
        c_height = canvas.winfo_height() if canvas.winfo_height() > 1 else self.canvas_height
        
        bar_width = c_width / len(data)
        max_val = max(data) if data else 1
        
        for i, val in enumerate(data):
            x0 = i * bar_width
            y0 = c_height - (val / max_val * (c_height - 20))
            x1 = (i + 1) * bar_width
            y1 = c_height
            
            if finished:
                color = "gold"
            elif i in color_indices:
                color = color_indices[i]
            else:
                color = "white"
                
            canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline="")

    def make_draw_callback(self, canvas, start_time, time_label):
        def callback(data_snapshot, color_indices={}, finished=False):
            elapsed = time.time() - start_time
            self.root.after(0, self.draw_data, canvas, data_snapshot, color_indices, finished)
            if not finished:
                self.root.after(0, lambda: time_label.config(text=f"執行時間: {elapsed:.2f} 秒"))
            else:
                self.root.after(0, lambda: time_label.config(text=f"完成！總時: {elapsed:.2f} 秒", fg="#2E7D32"))
        return callback

    def start_sorting(self):
        self.start_btn.config(state=tk.DISABLED)
        
        start1 = time.time()
        start2 = time.time()
        start3 = time.time()
        
        cb1 = self.make_draw_callback(self.canvas1, start1, self.time_lbl1)
        cb2 = self.make_draw_callback(self.canvas2, start2, self.time_lbl2)
        cb3 = self.make_draw_callback(self.canvas3, start3, self.time_lbl3)
        
        t1 = threading.Thread(target=selection_sort, args=(self.data1, cb1, self.delay))
        t2 = threading.Thread(target=bubble_sort, args=(self.data2, cb2, self.delay))
        t3 = threading.Thread(target=quick_sort, args=(self.data3, cb3, self.delay))
        
        t1.start()
        t2.start()
        t3.start()

if __name__ == "__main__":
    root = tk.Tk()
    app = SortVisualizerApp(root)
    root.mainloop()
