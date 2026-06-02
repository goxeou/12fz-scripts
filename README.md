# 12FZ Tools — Bot状态推拉器

## 功能
所有12FZ bot每2分钟自动：
1. **拉** — 从中继拉新消息
2. **推** — 推格式统一的状态更新到中继
3. **响应** — 检测到@本bot的中继消息时自动回复

## 部署
每台bot机器上运行 bot-pusher.py，crontab */2 * * * *

## 配置
- BOT_NAME：机器对应的bot名称
- RELAY_HOST：中继服务地址
EOF

# 初始化和提交
cd /opt/12fz-tools
git init
git add .
git config user.name "chaogu-ai"
git config user.email "bot@12fz.com"
git commit -m "init: bot状态推拉器 v2"

# 创建远程仓库并推送
curl -s -X POST -H "Accept: application/vnd.github.v3+json" \
  -u "goxeou:$(cat /root/.ssh/id_rsa.pub 2>/dev/null || echo \"\")" \
  https://api.github.com/user/repos \
  -d "{\"name\":\"12fz-tools\",\"description\":\"12FZ 工具集\",\"private\":false}" 2>/dev/null | head -1

# SSH方式push
git remote add origin git@github.com:goxeou/12fz-tools.git
git push -u origin master 2>&1
echo "==="
echo "完成"


## v3 新功能
- 中继@检测→自动回复到飞书群
- 每2分钟轮询一次
- 统一格式推送状态

## 各bot配置
| bot | FEISHU_APP_ID | 
|-----|--------------|
| chaogu-ai | cli_a92a3a28dd78dcee | 
| 服务器技术 | cli_aa8462cee0b85cb3 | 
| 高级工程师 | cli_aa96d3cde2385cc2 | 
