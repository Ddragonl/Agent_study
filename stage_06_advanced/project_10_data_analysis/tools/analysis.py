
import sys
import io
import os
import matplotlib
# 强制使用非交互式后端，防止在非主线程中调用 GUI 导致 RuntimeError
# 必须在导入 pyplot 之前设置
matplotlib.use('Agg')
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import traceback

def execute_analysis_code(code: str) -> str:
    """
    在受控环境中执行 Python 代码。
    支持 pandas, matplotlib, seaborn。
    捕获 stdout 并返回。
    """
    # 1. 设置缓冲区以捕获 stdout
    old_stdout = sys.stdout
    redirected_output = io.StringIO()
    sys.stdout = redirected_output
    
    # 2. 设置绘图以保存到文件而不是显示
    # 定义保存路径
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    def save_plot(filename='analysis_result.png'):
        filepath = os.path.join(output_dir, filename)
        try:
            plt.savefig(filepath)
            print(f"图表已保存至: {filepath}")
        except Exception as e:
            print(f"保存图表失败: {str(e)}")
        finally:
            plt.close() # 确保关闭图像，释放内存
        
    # 3. 执行上下文
    # 预导入常用库到命名空间
    local_scope = {
        "pd": pd,
        "plt": plt,
        "sns": sns,
        "save_plot": save_plot
    }
    
    # 4. 中文字体修复 (自动注入)
    # 尝试多种常见中文字体，以适应不同操作系统
    font_fix = """
import platform
system_name = platform.system()
if system_name == 'Windows':
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun', 'Malgun Gothic']
elif system_name == 'Darwin': # macOS
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'PingFang SC', 'Heiti TC']
else: # Linux
    plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'Noto Sans CJK SC', 'SimHei']

plt.rcParams['axes.unicode_minus'] = False
"""
    full_code = font_fix + "\n" + code

    try:
        # 执行
        exec(full_code, local_scope)
        result = redirected_output.getvalue()
        if not result:
            result = "代码执行成功 (无输出)。"
        return result
    except Exception as e:
        return f"执行代码出错:\n{traceback.format_exc()}"
    finally:
        # 恢复 stdout
        sys.stdout = old_stdout

if __name__ == "__main__":
    # 测试
    code = """
data = {'a': [1, 2, 3], 'b': [4, 5, 6]}
df = pd.DataFrame(data)
print(df.describe())
plt.figure()
plt.plot(df['a'], df['b'])
save_plot('test_plot.png')
"""
    print(execute_analysis_code(code))
