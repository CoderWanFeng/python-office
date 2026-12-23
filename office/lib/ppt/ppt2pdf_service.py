"""
1. 如何设置编辑器字体的大小?
File(文件)-> Settings(设置) -> Editor(编辑器) -> Font(字体), 修改字体的大小
2. 注释: 代码的解释说明
"""

# 1). 导入需要的模块(打开应用程序的模块)
import win32com.client
import os


def ppt2pdf_single(filename: str, output_filename: str) -> None:
    """PPT文件导出为PDF格式。
    
    Args:
        filename (str): PPT文件的名称
        output_filename (str): 导出的PDF文件的名称
    """
    # 2). 打开PPT程序
    ppt_app = win32com.client.Dispatch('PowerPoint.Application')
    # ppt_app.Visible = True  # 程序操作应用程序的过程是否可视化

    try:
        # 3). 通过PPT的应用程序打开指定的PPT文件
        # filename = "C:/Users/Administrator/Desktop/PPT办公自动化/poppt/PPT素材1.pptx"
        # output_filename = "C:/Users/Administrator/Desktop/PPT办公自动化/poppt/PPT素材1.popdf"
        ppt = ppt_app.Presentations.Open(filename)

        # 4). 打开的PPT另存为pdf文件。17数字是ppt转图片，32数字是ppt转pdf。
        ppt.SaveAs(output_filename, 32)
    finally:
        # 退出PPT程序：无论打开/另存是否失败都要 Quit，避免遗留隐藏的 PowerPoint 进程
        ppt_app.Quit()


