import torch
x=[2,8,9,16,23,35]
#1 检查x是否为tensor对象
print(torch.is_tensor(x))
torch.is_storage(x)
torch.is_tensor(x)
y=torch.randint(1,2,[1,1])
z=torch.randn(10)
print(z)
print(y)

