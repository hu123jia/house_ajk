# 1 加载库
import time
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import torch.nn as nn
import torchvision
from torchvision import datasets, transforms
from torchvision.utils import save_image, make_grid
import torchvision.models as models
import torch
from torch import optim
from torch.utils.tensorboard import SummaryWriter
from torch.xpu import device
from torch.utils.data import Dataset, DataLoader

import numpy as np
import matplotlib
import matplotlib.pyplot as plt

matplotlib.use('Agg')  # 使用非交互式后端
def tb_writer():
    timer = time.strftime("%Y%m%d-%H%M%S")
    writer = SummaryWriter(log_dir='./logs/'+timer)
    return writer

# 2 定义方法，显示图片
def image_show(inp, title):
    inp = inp.numpy().transpose((1, 2, 0))
    mean = np.array([0.485,0.456,0.406])
    std = np.array([0.229,0.224,0.225])
    inp = std * inp + mean
    inp = np.clip(inp, 0, 1)
    plt.imshow(inp)
    if title is not None:
        plt.title(title)
    # plt.pause(0.001)
    # plt.show()



# if __name__ == '__main__':



# 7 迁移学习 ：拿到一个成熟模型，进行模型微调
def get_model():
    model_pretrained = models.resnet50(pretrained=True) # 获取预训练模型
    #冻结预训练模型中的所有参数
    for param in model_pretrained.parameters():
        param.requires_grad = False
    # 微调模型 替换resnet最后的两层网络，返回一个新的模型
    model_pretrained.avgpool = nn.AdaptiveAvgPool2d((1, 1)) # 池化层替换
    model_pretrained.fc = nn.Sequential(
        nn.Flatten(), #所有维度拉平
        nn.BatchNorm1d(4096), # 扩大查看图片
        nn.Dropout(0.5), #丢弃部分数据
        nn.Linear(4096, 4096), # 线性层处理
        nn.ReLU(), # 激活层函数
        nn.BatchNorm1d(512) ,# 正则化
        nn.Linear(512,2),
        nn.Softmax(dim=1), # 损失函数
    )
    model = models.vgg19(pretrained=True)
    return model

# 8 更改池化层
class AdaptiveConcatPool2d(nn.Module):
    def __init__(self, size=None):
        super(AdaptiveConcatPool2d, self).__init__()
        self.size = size or (1,1) # 池化层的卷积和大小，默认值为（1,1）
        self.pool_one = nn.AdaptiveAvgPool2d(size)
        self.pool_two = nn.AdaptiveAvgPool2d(size)
    def forward(self, x):
        return torch.cat([self.pool_one(x), self.pool_two(x)], 1) # 链接 两个池化层

# 9 定义训练函数
def train(model, optimizer, train_loader, criterion, epochs, device, writer):
    """
    声明在模型训练时，采用batch Normalization 和Dropout
    batch Normalization :对网络中间的每层进行归一化处理，保证每层所提取的特征分不不会被破坏
    dropout 减少过拟合
    :param model:
    :param optimizer:
    :param train_loader:
    :param criterion:
    :param epochs:
    :param device:
    :param writer:
    :return:
    """
    model.train()
    total_loss = 0.0 # 总损失值初始化为0
    #循环读取训练数据集，更新模型参数
    for batch_idx, (data, target) in enumerate(train_loader):
        data, target = data.to(device), target.to(device)
        optimizer.zero_grad() # 梯度初始化为0
        output = model(data) #训练后的输出
        loss = criterion(output, target) # 计算损失
        loss.backward()  # 反向传播
        optimizer.step() #更新参数
        total_loss += loss.item() # 累计训练损失
    writer.add_scalar('Loss/train', total_loss / len(train_loader), epochs)
    writer.flush()
    return total_loss / len(train_loader) # 返回平均损失值

# 定义测试函数
def test(model, test_loader, writer, epochs, device,criterion):
    model.eval() #停止计算
    total_loss = 0.0 #损失和正确
    correct = 0
    #循环读取数据
    with torch.no_grad():
        for data, target in test_loader:
            data, target = data.to(device), target.to(device) # 部署数据到gpu
            # 预测输出
            output = model(data)
            # 计算损失
            total_loss += criterion(output, target).item()
            # 获取预测结果中每行数据概率最大的下标
            # _, preds = torch.max(output, dim=1)
            preds = torch.argmax(output, dim=1)
            # 累计预测正确的个数
            correct += torch.sum(torch.eq(preds, target.data).float())
            # correct += (preds == target.data).sum().item()
            acc = correct / len(test_loader)
            ### 增加 记录错误分类的图片 ###

        # 平均损失
        total_loss /= len(test_loader)
        # 正确率
        accurary = correct / len(test_loader)
        # 写入日志
        writer.add_scalar('Loss/test', total_loss / len(test_loader), epochs)
        writer.add_scalar('Accuracy/test', accurary, epochs)
        writer.flush()
        print("Test Loss:{:.4f},Accuracy:{:.4f}".format(total_loss , accurary))
    return accurary, total_loss

def train_epoch(model, optimizer, train_loader, criterion, epochs, device, writer):
    """
    返回一个训练好的模型
    :param model: 模型
    :param optimizer: 优化器
    :param train_loader: 训练集
    :param criterion: 损失函数
    :param epochs: 轮次
    :param device: 机器
    :param writer: 日志
    :return:
    """
    print("{0:20} | {1:20}| {2:20}| {3:20}|".format('Epoch', 'Train Loss', 'Test Loss', 'Accuracy'))
    base_score = np.inf #假设最好的预测值
    start = time.time() # 记录开始时间
    model_path = "E:\\WorkSpace\\workend_t\\model\\vgg19-dcbb9e9d.pth"
    for epoch in range(epochs):
        # train_loss = train(model, optimizer, dataloaders['train'], criterion, epochs, device, writer)
        accuracy, test_loss = test(model,train_loader, writer, epochs, device, criterion)
        if test_loss < base_score:
            base_score = test_loss
            torch.save(model.state_dict(), model_path) # 保存模型 state_dict变量存放寻来那个过程中需要学习的权重和偏执系数
        print("{0:20} | {1:20}| {2:20}| {3:20}|".format('Epoch', 'Train Loss', 'Test Loss', 'Accuracy'))
        writer.flush()
    # 训练完所耗费的时间
    time_all = time.time() - start
    # 输出时间信息
    print("Training Time: {0:.2f}s".format(time_all))

if __name__ == '__main__':

    # def main():
    # 3 定义超参数
    BATCH_SIZE = 8
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    # DEVICE = torch.device("gpu" if torch.cuda.is_available() else "cpu")
    EPOCHS = 10
    # 4 图片转化
    data_transforms = {
        'train': transforms.Compose([
            transforms.Resize(300),
            transforms.RandomResizedCrop(300),
            transforms.RandomHorizontalFlip(),
            transforms.CenterCrop(256)  ,
            transforms.ToTensor(),
            transforms.Normalize([0.485,0.456,0.406],
                                 [0.229,0.224,0.225])
            ]),
        'val': transforms.Compose([
            transforms.Resize(300),
            transforms.CenterCrop(256),
            transforms.ToTensor(),
            transforms.Normalize([0.485,0.456,0.406],
                                 [0.229,0.224,0.225])
        ])
    }
    # 5 操作数据集
    # 5.1 加载数据集路径
    data_path= "E:\WorkSpace\workend_t\chest_xray\chest_xray"
    image_datasets = {x:datasets.ImageFolder(os.path.join(data_path,x),
                                             data_transforms[x]) for x in ['train', 'val']}
    # 5.3 为数据集创建迭代器，读取数据
    dataloaders = {x: DataLoader(image_datasets[x],shuffle=True,
                                 batch_size=BATCH_SIZE,num_workers=4) for x in ['train', 'val']}

    # 5.3 训练集和验证集的大小（图片的数据量）
    data_sizes = { x: len(image_datasets[x]) for x in ['train', 'val']}

    # 5.4 获取标签的类型名称  nor 正常 pne 感染
    target_names = image_datasets['train'].classes
    LABEL = dict((v,k) for k,v in image_datasets['train'].class_to_idx.items())
    class_to_idx = image_datasets['train'].class_to_idx

    print('---' * 20)
    # 显示batch_size的图片

    #6.1读取8张图片
    datas, targets = next(iter(dataloaders['train']))
    # 6,2 将图片拼接到一起
    out = make_grid(datas, nrow=4, normalize=True,padding = 10)
    image_show(out, title=[target_names[x] for x in targets])

    # 将tensor转换成image
    inv_normalize = transforms.Normalize(mean=[-0.485/0.229,-0.456/0.224,-0.406/0.225]
                                         ,std=[1/0.229,1/0.224,1/0.225])
    writer = tb_writer()
    images, labels = next(iter(dataloaders['train'])) #获取一批数据
    grid = torchvision.utils.make_grid([inv_normalize(image) for image in images[:32]])
    writer.add_image('Xary grid',grid,0) #添加到Tensorboard
    writer.flush()
    model = get_model().to(DEVICE)
    criterion = nn.NLLLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    train_epoch(model, optimizer, dataloaders['val'], criterion, EPOCHS, DEVICE, writer)
    writer.close()