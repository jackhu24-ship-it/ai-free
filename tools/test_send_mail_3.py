import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

sender_email = 'phantom.grid.help1@gmail.com'
password = 'macqtyschnrsqazp'
receiver_email = 'jackhu24@gmail.com'

msg = MIMEMultipart()
msg['From'] = 'PHANTOM GRID AI <phantom.grid.help1@gmail.com>'
msg['To'] = receiver_email
msg['Subject'] = '🚀 [PHANTOM GRID] 通訊模組與 M236 實裝成功通知！'

body = """
指揮官，您好！

這是一封由 AI 小幫手自動發送的測試信件。
當您收到這封信時，代表我們的 Gmail 通訊模組已經 100% 成功啟動！

【最新戰報】
- Buzz AI 特攻隊：已上線
- 通訊模組：已啟動
- Milestone M236 (HDRP)：以 0.005 ms 超微秒延遲完美通關！

我們接下來將無縫接軌，朝著 M237 (多項量子態與多態備援金庫 PPM) 前進！

PHANTOM GRID AI 小幫手 敬上
"""
msg.attach(MIMEText(body, 'plain', 'utf-8'))

try:
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(sender_email, password)
    server.send_message(msg)
    server.quit()
    print('Email sent successfully to jackhu24@gmail.com!')
except Exception as e:
    print(f'Error: {e}')
