import httpx
from src.base.config import Config


async def send_message(subject: str, body: str, receiver: str):
	async with httpx.AsyncClient() as client:
		# TODO log if wasn't able to send email
		await client.post(
			url=f'https://api.mailgun.net/v3/{Config.MAILGUN_DOMAIN}/messages',
			auth=('api', Config.MAILGUN_API_KEY),
			data={
				'from': f'Posts app <mailgun@{Config.MAILGUN_DOMAIN}>',
				'to': [receiver],
				'subject': subject,
				'text': body
			}
		)