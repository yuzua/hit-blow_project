import asyncio
import websockets
import json
import random

PORT_MASTER = 8088
URL         = f"ws://localhost:{PORT_MASTER}"
YOUR_NAME	= "kawa"
NUMBER      = 9876

class MatchManagement():

	def __init__(self):
		# 全ての選択肢
		self.candidates = [[], []]
		# 各結果を元に考えらる選択肢
		self.narrowed_candidates = []
		self.narrowed_candidates_shuffle = []
	
	def initial_count(self):
		"""
		最初の候補となる数字のリストを生成します。
		各数字は0000から9999の範囲で、重複する数字を含みません。
		"""
		candidates = [[], []]
		for num in range(10000):
			s_num = str(num).zfill(4)  # 4桁のゼロ埋め文字列に変換
			if len(set(s_num)) == 4:  # 各桁の数字が重複していないか確認
				candidates[0].append(num)
				candidates[1].append(num)
		self.candidates = candidates
		self.narrowed_candidates = candidates[0]
		self.narrowed_candidates_shuffle = candidates[1]

	def check(self, candidate, guess, hit_count, blow_count):
		"""
		予想した数字と候補の数字のヒット数とブロー数が一致するか確認します。

		Args:
			candidate (int): 候補の数字
			guess (int): 予想した数字
			hit_count (int): 入力されたヒット数
			blow_count (int): 入力されたブロー数

		Returns:
			bool: ヒット数とブロー数が一致する場合はTrue、それ以外はFalse
		"""
		s_candidate = str(candidate).zfill(4)
		s_guess = str(guess).zfill(4)
		hits = 0
		blows = 0

		# ヒット数を数える
		for i in range(4):
			if s_guess[i] == s_candidate[i]:
				hits += 1

		# ブロー数を数える
		for i in range(4):
			for j in range(4):
				if i == j:
					continue
				if s_guess[i] == s_candidate[j]:
					blows += 1

		return hits == hit_count and blows == blow_count

	def check_shuffle(self, candidate, guess, hit_count, blow_count):
		"""
		予想した数字と候補の数字のヒット数とブロー数が一致するか確認します。

		Args:
			candidate (int): 候補の数字
			guess (int): 予想した数字
			hit_count (int): 入力されたヒット数
			blow_count (int): 入力されたブロー数

		Returns:
			bool: ヒット数とブロー数が一致する場合はTrue、それ以外はFalse
		"""
		s_candidate = str(candidate).zfill(4)
		s_guess = str(guess).zfill(4)
		blows = 0

		# ブロー数を数える
		for i in range(4):
			for j in range(4):
				if s_guess[i] == s_candidate[j]:
					blows += 1
		return blows == blow_count + hit_count

	def narrowdown(self, guess, hit_count, blow_count):
		"""
		ヒット数とブロー数に基づいて候補のリストを絞り込みます。

		Args:
			candidates (list): 現在の候補のリスト
			guess (int): 予想した数字
			hit_count (int): 入力されたヒット数
			blow_count (int): 入力されたブロー数

		Returns:
			list: 絞り込まれた候補の新しいリスト
		"""
		self.narrowed_candidates = [
			candidate for candidate in self.narrowed_candidates if self.check(candidate, guess, hit_count, blow_count)
		]

	def narrowdown_shuffle(self, guess, hit_count, blow_count):
		"""
		ヒット数とブロー数に基づいて候補のリストを絞り込みます。

		Args:
			candidates (list): 現在の候補のリスト
			guess (int): 予想した数字
			hit_count (int): 入力されたヒット数
			blow_count (int): 入力されたブロー数

		Returns:
			list: 絞り込まれた候補の新しいリスト
		"""
		self.narrowed_candidates_shuffle = [
			candidate for candidate in self.narrowed_candidates_shuffle if self.check_shuffle(candidate, guess, hit_count, blow_count)
    ]

	def update_narrowed_candidates(self, data):
		guess = data["body"]["result"]["number"]
		hit_count = data["body"]["result"]["hit"]
		blow_count = data["body"]["result"]["blow"]

		self.narrowdown(guess, hit_count, blow_count)
		self.narrowdown_shuffle(guess, hit_count, blow_count)


def generate_unique_4digit_number() -> str:
    digits = random.sample(range(10), 4)
    return ''.join(map(str, digits))

def make_response_PlayerName(player_name: str) -> str:
	response = {
		"messageType": "requestPlayerName",
		"body": {
			"playerName": player_name
		}
	}

	return json.dumps(response)

def make_response_SecretNumber(number: int) -> str:
	response = {
		"messageType": "requestSecretNumber",
		"body": {
			"number": str(number)
		}
	}

	return json.dumps(response)


def make_response_ItemAction() -> str:
	response = {
		"messageType": "requestItemAction-pass",
		"body": {
			"action": "pass"
		}
	}

	return json.dumps(response)


def make_response_ChallengeNumber(number: int) -> str:
	number_str = str(number) if len(str(number)) == 4 else "0" + str(number)
	response = {
		"messageType": "requestChallengeNumber",
		"body": {
			"action": "call",
			"number": number_str
		}
	}

	return json.dumps(response)

async def main():
	match_management_instance = MatchManagement()
	match_management_instance.initial_count()
	try: 
		async with websockets.connect(URL) as websocket:
			print("起動!!")
			while True:
				message = await websocket.recv()
				data = json.loads(message)
				message_type = data.get("messageType")
				print(f"recv: {data}")
				response = None
				if message_type == "requestPlayerName":
					response = make_response_PlayerName(YOUR_NAME)
					await websocket.send(response)
				elif message_type == "requestSecretNumber":
					response = make_response_SecretNumber(NUMBER)
					await websocket.send(response)
				elif message_type == "requestItemAction":
					response = make_response_ItemAction()
					await websocket.send(response)
				elif message_type == "requestChallengeNumber":
					challenge_number = match_management_instance.narrowed_candidates[0]
					response = make_response_ChallengeNumber(challenge_number)
					await websocket.send(response)
				elif message_type == "challengeResult":
					match_management_instance.update_narrowed_candidates(data)
				elif message_type == "roundResult":
					print("Round end-------------------------------")
					match_management_instance = MatchManagement()
					match_management_instance.initial_count()
				elif message_type == "gameResult":
					print("game set")
					return

				print(f"send: {response}")

	except json.JSONDecodeError:
		print("Invalid JSON received")
	except websockets.exceptions.ConnectionClosedError as e:
		print(f"Connection closed: {e}")
	except Exception as e:
		print(f"Unexpected error: {e}")

if __name__ == "__main__":
	asyncio.run(main())
