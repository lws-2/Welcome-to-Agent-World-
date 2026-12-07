# Welcome to Agent world

Python 桌面粒子动画。打开窗口后，粒子会聚成两行文字 **Hello, Welcome to Agent World!**。移动鼠标可以拨开粒子，按空格重播，按 `Esc` 关闭窗口。

## 运行

在工程目录打开终端。如果本机还没有 `git_use_test` 环境，先创建环境。

```powershell
conda env create -f environment.yml
```

在 VS Code 中打开此目录，按 `Ctrl+Shift+B` 启动粒子动画。也可以在终端运行同一个入口。

```powershell
conda run --no-capture-output -n git_use_test python main.py
```
