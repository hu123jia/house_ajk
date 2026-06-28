#1.加载必要的库
import torch
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
from torchvision import datasets, transforms

#2.定义超参数
BATCH_SIZE=16 #没批处理的数据
DEVICE=torch.device("cuda" if torch.cuda.is_available() else "cpu") #判断是否使用gpu
EPOCHS=10 #训练数据集的轮次
#3.构建pipeline，对图像做处理
pipeline=transforms.Compose([
    transforms.ToTensor(),  #将图片转成tensor
    transforms.Normalize((0.1307,), (0.3081,)) #正则化，降低模型复杂度
])
# 4.下载加载数据
from torch.utils.data import  DataLoader

# 下载数据集
train_set = datasets.MNIST(root='data', train=True,
                           transform=pipeline, download=True)
test_set = datasets.MNIST(root='data', train=False,
                          transform=pipeline, download=True)

# 加载数据
train_loader = DataLoader(train_set, batch_size=BATCH_SIZE, shuffle=True)

test_loader = DataLoader(test_set, batch_size=BATCH_SIZE, shuffle=True)
## 插入代码，显示mnist中的图片
with open("./data/MNIST/raw/train-images-idx3-ubyte", "rb") as f:
    file=f.read()
image3 = [int(str(item).encode('ascii'),16) for item in file[16 : 16+784]]
print(image3)
# import cv2
import numpy as np
from PIL import Image
#解决出现超长的byte数字
image3_np = np.clip(image3,0, 255).astype(np.uint8).reshape(28, 28,1)
# image3_np = (image3 * 255).byte().cpu().numpy().reshape(28, 28,1)
image3_np = image3_np.squeeze(-1)
print(type(image3_np))          # 应该是 <class 'numpy.ndarray'>
print(image3_np.shape)          # 应该是 (28, 28, 1)
print(image3_np.dtype)          # 应该是 uint8
print(image3_np.min(), image3_np.max())  # 应该在 0~255 之间
# cv2.imwrite("./test.jpg",image3_np)
img = Image.fromarray(image3_np, mode='L')  # 'L' 代表灰度图
img.save("./test_pil.jpg")
print("PIL 保存成功！")
print(torch.cuda.is_available())          # 应该输出 True
print(torch.cuda.get_device_name(0))      # 输出你的显卡型号
# 5.构建网络模型
class Net(nn.Module):
    def __init__(self):
        super(Net, self).__init__()
        self.conv1 = nn.Conv2d(1, 10, kernel_size=5) #1:灰度图片的通道 10 ：输出通道 5 kernel的卷积和
        self.conv2 = nn.Conv2d(10, 20, kernel_size=5)#10:输入通道 20 ：输出通道 5 kernel的卷积和
        self.fc1 = nn.Linear(1280, 50) # 1280 输入通道    50 输出通道
        self.fc2 = nn.Linear(50, 10)# 50 输入通道    10 输出通道
    def forward(self, x):
        input_size = x.size(0) #batchsize
        x = self.conv1(x) #输入batch *1 *28 *28 输出 batch*10*24*24（28-5+1）
        x = F.relu(x) #保持shpae不变，输出batch*10*24*24
        x = F.max_pool2d(x, 2, 2) #输入 batch*10*24*24 输出：batch*10*12*12

        x = self.conv2(x) #输入batch *1 *28 *28 输出 batch*10*24*24（28-5+1）
        x = F.relu(x) #保持shpae不变，输出batch*10*24*24

        x =x.view(input_size, -1) # 拉平 -1 自动计算维度 20*10*10

        x = self.fc1(x) #输入 batch *  20*10*10 输出batch *500
        x = F.relu(x)  #保持shape不变

        x = self.fc2(x) #输入 batch *  500 输出batch *10
        log_out = F.log_softmax(x, dim=1) #计算分类后的，每个数字的概率值
        return log_out
# 6.定义优化器
model = Net().to(DEVICE)

optimizer = optim.Adam(model.parameters())
# 7、定义训练方法
def train_model(model, device, train_loader, optimizer, epochs):
    model.train()#模型训练
    for batch_idx, (data, target) in enumerate(train_loader):
        data, target = data.to(device), target.to(device) #部署到devices行面
        optimizer.zero_grad() #梯度初始化0
        output = model(data) #训练后的结果
        loss = F.cross_entropy(output, target) #计算损失
        pred = output.max(1, keepdim=True)[0] #pred = output.argmax(dim=1) 找到概率值得最大下标
        loss.backward() #反向传播
        optimizer.step() #参数优化
        if batch_idx % 100 == 0:
            print("train epoch : {:.6f}".format(batch_idx,loss.item()))

# 8、定义测试方法
def test_model(model, device, test_loader):
    model.eval()#模型验证
    test_loss = 0.0 #测试损失
    correct = 0 #正确率
    total = 0
    with torch.no_grad(): #不会计算梯度，不会进行反向传播
        for data, target in test_loader:
            data, target = data.to(device), target.to(device) #部署到device上
            output = model(data) #测试数据
            #计算测试损失
            test_loss += F.cross_entropy(output, target).item()
            pred = output.max(1, keepdim=True)[1]  # pred = output.argmax(dim=1) 找到概率值得最大下标
            correct += pred.eq(target.view_as(pred)).sum().item()#累计正确的值
        test_loss /= len(test_loader.dataset)
        print("test average loss: {:.6f} correct : {:.3f}".
              format(test_loss, correct * 100 / len(test_loader.dataset)))
# 9、调用方法
for epoch in range(1, EPOCHS + 1):
    train_model(model, DEVICE, train_loader, optimizer, epoch)
    test_model(model, DEVICE, test_loader)