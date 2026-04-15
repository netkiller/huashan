git pull
cd chatgpt
docker build --tag netkiller/chatgpt:latest .
cd ..
python docker.py -e gpt up
python docker.py -e gpt logs -f chatgpt-ipv6