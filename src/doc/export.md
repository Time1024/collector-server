### 导出requirements
pip install pipdeptree

pipdeptree | Select-String -Pattern "^\w" | Out-File -Encoding utf8 -FilePath requirements.txt
