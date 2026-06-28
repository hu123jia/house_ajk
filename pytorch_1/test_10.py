import torch
from torchvision import datasets
import gzip
import os

# 设置路径
raw_dir = r'E:\WorkSpace\house_pa\spider-course\pytorch_1\data\MNIST\raw'
processed_dir = r'E:\WorkSpace\house_pa\spider-course\pytorch_1\data\MNIST\processed'

# 确保 processed 目录存在
os.makedirs(processed_dir, exist_ok=True)

# 定义处理函数：读取 .gz 文件并保存为 .pt
def process_mnist_file(filename, key):
    with gzip.open(os.path.join(raw_dir, filename), 'rb') as f:
        data = f.read()
        # 前16个字节是头信息，跳过
        data = torch.frombuffer(bytearray(data[16:]), dtype=torch.uint8)
        # 如果标签文件只有一维，直接保存；图像文件需要reshape
        if 'labels' in filename:
            data = data.clone()
        else:
            data = data.clone().view(-1, 28, 28)
        torch.save(data, os.path.join(processed_dir, key))
        print(f"Saved {key}")

# 处理四个文件
process_mnist_file('train-images-idx3-ubyte.gz', 'train_images.pt')
process_mnist_file('train-labels-idx1-ubyte.gz', 'train_labels.pt')
process_mnist_file('t10k-images-idx3-ubyte.gz', 'test_images.pt')
process_mnist_file('t10k-labels-idx1-ubyte.gz', 'test_labels.pt')

print("All done!")