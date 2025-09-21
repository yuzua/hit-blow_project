import asyncio
import websockets
import json
import random

PORT_MASTER = 8088
URL         = f"ws://localhost:{PORT_MASTER}"
YOUR_NAME	= "PiFeb"

class MatchManagement():
	SECRET_NUMBERS = (2587, 4210, 9652, 6789)

	def __init__(self):
		# 全ての選択肢
		self.candidates = [[], [], [], []]
		# 各結果を元に考えらる選択肢
		self.narrowed_candidates = []
		self.narrowed_candidates_shuffle = []
		self.my_candidates = []
		self.my_candidates_shuffle = []
		self.pre_guess = 9204
		self.current_number = None
		self.is_first = True
		self.used_target_item = False
		# self.used_high_and_low_item = False
		self.used_shuffle_item = False
		self.used_chenge_item = False
		self.just_picked = False
		self.picked_number = 0
	
	def initial_count(self):
		"""
		最初の候補となる数字のリストを生成します。
		各数字は0000から9999の範囲で、重複する数字を含みません。
		"""
		candidates = [[], [], [], []]
		for num in range(10000):
			s_num = str(num).zfill(4)  # 4桁のゼロ埋め文字列に変換
			if len(set(s_num)) == 4:  # 各桁の数字が重複していないか確認
				candidates[0].append(s_num)
				candidates[1].append(s_num)
				candidates[2].append(s_num)
				candidates[3].append(s_num)
		self.candidates = candidates
		self.narrowed_candidates = candidates[0]
		self.narrowed_candidates_shuffle = candidates[1]
		self.my_candidates = candidates[2]
		self.my_candidates_shuffle = candidates[3]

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

	def narrowdown_enemy(self, guess, hit_count, blow_count):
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

	def narrowdown_enemy_shuffle(self, guess, hit_count, blow_count):
		self.narrowed_candidates_shuffle = [
			candidate for candidate in self.narrowed_candidates_shuffle if self.check_shuffle(candidate, guess, hit_count, blow_count)
    	]

	def narrowdown_my(self, guess, hit_count, blow_count):
		self.my_candidates = [
			candidate for candidate in self.my_candidates if self.check(candidate, guess, hit_count, blow_count)
		]
	
	def narrowdown_my_shuffle(self, guess, hit_count, blow_count):
		self.my_candidates_shuffle = [
			candidate for candidate in self.my_candidates_shuffle if self.check_shuffle(candidate, guess, hit_count, blow_count)
		]

	def update_narrowed_candidates(self, data):
		guess = data["body"]["result"]["number"]
		hit_count = data["body"]["result"]["hit"]
		blow_count = data["body"]["result"]["blow"]

		self.pre_guess = guess
		self.narrowdown_enemy(guess, hit_count, blow_count)
		self.narrowdown_enemy_shuffle(guess, hit_count, blow_count)
	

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

def is_target(pre_guess):
	number = (i for i in range(0, 10))
	pre_guess_list = list(str(pre_guess))
	unused_number = [str(i) for i in number if i not in pre_guess_list]
	return unused_number[-1]

def is_shuffle(pre_guess, mm) -> str:
	shuffled_number = str(mm.current_number).zfill(4)
	digits = list(shuffled_number)
	random.shuffle(digits)
	shuffled_number = ''.join(digits)
	mm.current_number = shuffled_number
	return shuffled_number


def is_change(mm: MatchManagement):
	mm.current_number = str(mm.current_number).zfill(4)
	n_to_str = list(mm.current_number)
	high_low = ["0", "1", "2", "3", "4"] if n_to_str[mm.picked_number] in ["0", "1", "2", "3", "4"] else ["5", "6", "7", "8", "9"]
	high_low = [n for n in high_low if n not in mm.current_number]
	n_to_str[mm.picked_number] = random.choice(high_low)
	res = "".join(n_to_str)
	mm.current_number = int("".join(n_to_str))
	return res

def make_response_ItemAction(pre_guess, use_item_name, mm) -> str:
	if use_item_name == "target":
		response = {
			"messageType": "requestItemAction-target",
			"body": {
				"action": "target", 
				"number": is_target(pre_guess),
			}
	 	}
	# elif use_item_name == "high_and_low":
	# 	response = {
	# 		"messageType": "requestItemAction-high-low",
	# 		"body": {
	# 			"action": "high-low",
	# 		}
	# 	}
	elif use_item_name == "shuffle":
		response = {
			"messageType": "requestItemAction-shuffle",
			"body": {
				"action": "shuffle",
				"number": is_shuffle(pre_guess, mm),
			}
		}
	elif use_item_name == "change":
		response = {
			"messageType": "requestItemAction-change",
			"body": {
				"action": "change",
				"number": is_change(mm),
			}
		}
	else:
		response = {
			"messageType": "requestItemAction-pass",
			"body": {
				"action": "pass",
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


def receive_used_pass():
	print("pass")

def receive_used_target(data: dict, mm: MatchManagement):
	number = data["result"]["number"]
	position = data["result"]["position"]
	if position != -1:
		mm.just_picked = True
		mm.picked_number = position
		mm.my_candidates = [
			candidate for candidate in mm.my_candidates if candidate[position] == number
		]
		mm.my_candidates_shuffle = [
			candidate for candidate in mm.my_candidates_shuffle if number in list(candidate)
		]
	else:
		mm.my_candidates = [
			c for c in mm.my_candidates if number not in list(c)
		]
		mm.my_candidates_shuffle = [
			c for c in mm.my_candidates_shuffle if number not in list(c)
		]

def receive_used_high_low(data: dict):
	high = data["result"]["high"]
	low = data["result"]["low"]
	#high and low処理

def receive_used_shuffle(mm: MatchManagement):
	mm.my_candidates = mm.my_candidates_shuffle

def receive_used_change(data, mm):
	position = data["result"]["position"]
	high_low = data["result"]["high-low"]
	new_array = []
	if (high_low == "high"):
		for element in mm.narrowed_candidates:
			element_list = list(element)
			if (element_list[position] == "5"):
				if ("6" not in element_list):
					tmp = element_list
					tmp[position] = "6"
					new_array.append("".join(tmp))
				if ("7" not in element_list):
					tmp = element_list
					tmp[position] = "7"
					new_array.append("".join(tmp))
				if ("8" not in element_list):
					tmp = element_list
					tmp[position] = "8"
					new_array.append("".join(tmp))
				if ("9" not in element_list):
					tmp = element_list
					tmp[position] = "9"
					new_array.append("".join(tmp))
			if (element_list[position] == "6"):
				if ("5" not in element_list):
					tmp = element_list
					tmp[position] = "5"
					new_array.append("".join(tmp))
				if ("7" not in element_list):
					tmp = element_list
					tmp[position] = "7"
					new_array.append("".join(tmp))
				if ("8" not in element_list):
					tmp = element_list
					tmp[position] = "8"
					new_array.append("".join(tmp))
				if ("9" not in element_list):
					tmp = element_list
					tmp[position] = "9"
					new_array.append("".join(tmp))
			if (element_list[position] == "7"):
				if ("5" not in element_list):
					tmp = element_list
					tmp[position] = "5"
					new_array.append("".join(tmp))
				if ("6" not in element_list):
					tmp = element_list
					tmp[position] = "6"
					new_array.append("".join(tmp))
				if ("8" not in element_list):
					tmp = element_list
					tmp[position] = "8"
					new_array.append("".join(tmp))
				if ("9" not in element_list):
					tmp = element_list
					tmp[position] = "9"
					new_array.append("".join(tmp))
			if (element_list[position] == "8"):
				if ("5" not in element_list):
					tmp = element_list
					tmp[position] = "5"
					new_array.append("".join(tmp))
				if ("6" not in element_list):
					tmp = element_list
					tmp[position] = "6"
					new_array.append("".join(tmp))
				if ("7" not in element_list):
					tmp = element_list
					tmp[position] = "7"
					new_array.append("".join(tmp))
				if ("9" not in element_list):
					tmp = element_list
					tmp[position] = "9"
					new_array.append("".join(tmp))
			if (element_list[position] == "9"):
				if ("5" not in element_list):
					tmp = element_list
					tmp[position] = "5"
					new_array.append("".join(tmp))
				if ("6" not in element_list):
					tmp = element_list
					tmp[position] = "6"
					new_array.append("".join(tmp))
				if ("7" not in element_list):
					tmp = element_list
					tmp[position] = "7"
					new_array.append("".join(tmp))
				if ("8" not in element_list):
					tmp = element_list
					tmp[position] = "8"
					new_array.append("".join(tmp))
	elif (high_low == "low"):
		for element in mm.narrowed_candidates:
			element_list = list(element)
			if (element_list[position] == "0"):
				if ("1" not in element_list):
					tmp = element_list
					tmp[position] = "1"
					new_array.append("".join(tmp))
				if ("2" not in element_list):
					tmp = element_list
					tmp[position] = "2"
					new_array.append("".join(tmp))
				if ("3" not in element_list):
					tmp = element_list
					tmp[position] = "3"
					new_array.append("".join(tmp))
				if ("4" not in element_list):
					tmp = element_list
					tmp[position] = "4"
					new_array.append("".join(tmp))
			if (element_list[position] == "1"):
				if ("0" not in element_list):
					tmp = element_list
					tmp[position] = "0"
					new_array.append("".join(tmp))
				if ("2" not in element_list):
					tmp = element_list
					tmp[position] = "2"
					new_array.append("".join(tmp))
				if ("3" not in element_list):
					tmp = element_list
					tmp[position] = "3"
					new_array.append("".join(tmp))
				if ("4" not in element_list):
					tmp = element_list
					tmp[position] = "4"
					new_array.append("".join(tmp))
			if (element_list[position] == "2"):
				if ("0" not in element_list):
					tmp = element_list
					tmp[position] = "0"
					new_array.append("".join(tmp))
				if ("1" not in element_list):
					tmp = element_list
					tmp[position] = "1"
					new_array.append("".join(tmp))
				if ("3" not in element_list):
					tmp = element_list
					tmp[position] = "3"
					new_array.append("".join(tmp))
				if ("4" not in element_list):
					tmp = element_list
					tmp[position] = "4"
					new_array.append("".join(tmp))
			if (element_list[position] == "3"):
				if ("0" not in element_list):
					tmp = element_list
					tmp[position] = "0"
					new_array.append("".join(tmp))
				if ("1" not in element_list):
					tmp = element_list
					tmp[position] = "1"
					new_array.append("".join(tmp))
				if ("2" not in element_list):
					tmp = element_list
					tmp[position] = "2"
					new_array.append("".join(tmp))
				if ("4" not in element_list):
					tmp = element_list
					tmp[position] = "4"
					new_array.append("".join(tmp))
			if (element_list[position] == "4"):
				if ("0" not in element_list):
					tmp = element_list
					tmp[position] = "0"
					new_array.append("".join(tmp))
				if ("1" not in element_list):
					tmp = element_list
					tmp[position] = "1"
					new_array.append("".join(tmp))
				if ("2" not in element_list):
					tmp = element_list
					tmp[position] = "2"
					new_array.append("".join(tmp))
				if ("3" not in element_list):
					tmp = element_list
					tmp[position] = "3"
					new_array.append("".join(tmp))
	mm.narrowed_candidates = new_array
			
	

def receive_player_action(data: dict, mm: MatchManagement) -> None:
	if not data["body"]["actionResults"] or len(data["body"]["actionResults"]) <= 1:#["items"]["oneOf"]) <= 1:
		return

	if len(data["body"]["actionResults"]) == 2:
		action = data["body"]["actionResults"]
		if action[0]["action"] == "target":
			receive_used_target(action[0], mm)
		elif action[0]["action"] == "high-low":
			receive_used_high_low(action[0])
		elif action[0]["action"] == "shuffle" or action[1]["action"] == "shuffle":
			receive_used_shuffle(mm)
		elif action[0]["action"] == "change":
			receive_used_change(action[0], mm)
		elif action[1]["action"] == "change":
			receive_used_change(action[1], mm)

def update_enemy_candidates_by_target(data: dict, mm: MatchManagement) -> None:
	position = int(data["body"]["result"]["position"])
	number = str(data["body"]["result"]["number"])
	if position != -1:
		mm.narrowed_candidates = [
			candidate for candidate in mm.narrowed_candidates if candidate[position] == number
		]
		mm.narrowed_candidates_shuffle = [
			candidate for candidate in mm.narrowed_candidates_shuffle if number in list(candidate)
		]
	else:
		mm.narrowed_candidates = [
			c for c in mm.narrowed_candidates if number not in list(c)
		]
		mm.narrowed_candidates_shuffle = [
			c for c in mm.narrowed_candidates_shuffle if number not in list(c)
		]

def update_my_candidates_by_change(num: int, pre_n: int, mm: MatchManagement) -> None:
	my_secret_number = str(mm.current_number)
	index = my_secret_number.find(num)
	high_low = [[0, 1, 2, 3, 4] if num in [0, 1, 2, 3, 4] else [5, 6, 7, 8, 9]]
	high_low = [n for n in high_low if n not in my_secret_number]
	high_low.append(num)
	high_low.pop(pre_n)
	mm.my_candidates = [
		candidate for candidate in mm.candidates if (candidate in mm.my_candidates or candidate[index] in high_low) and pre_n != candidate[index]
	]
	mm.my_candidates_shuffle = [
		c for c in mm.my_candidates_shuffle if (c in mm.my_candidates_shuffle or c[0] in high_low or c[1] in high_low or c[2] in high_low or c[3] in high_low) and pre_n != c[index]
	]


def should_use_shuffle(mm: MatchManagement) -> bool:
	if len(mm.my_candidates) < 150:
		return True
	else:
		return False

def judge_use_change(mm: MatchManagement):
	my_secret_number_s = str(mm.current_number)
	my_secret_number_list = list(my_secret_number_s.zfill(4))
	cnt = [0, 0, 0, 0]
	for idx, s in enumerate(my_secret_number_list):
		for candidate in mm.my_candidates:
			if s == candidate[idx]:
				cnt[idx] += 1
	if min(cnt) < 150:
		return True, cnt.index(min(cnt))
	else:
		return False, -1


async def main():
	match_management_instance = MatchManagement()
	match_management_instance.initial_count()
	n_round = 0
	is_attack_tarn = True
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
					match_management_instance.current_number = match_management_instance.SECRET_NUMBERS[n_round]
					response = make_response_SecretNumber(match_management_instance.SECRET_NUMBERS[n_round])
					await websocket.send(response)
				elif message_type == "requestItemAction":
					flg, idx = judge_use_change(match_management_instance)
					if is_attack_tarn and not match_management_instance.used_target_item:
						use_item_name = "target"
					# elif is_attack_tarn not match_management_instance.used_high_and_low_item:
					# 	use_item_name = "high_and_low"
					# TODO:閾値で判断する条件式を追加する 
					elif not match_management_instance.used_shuffle_item and should_use_shuffle(match_management_instance):
						use_item_name = "shuffle"
					elif not match_management_instance.used_chenge_item and (flg or match_management_instance.just_picked):
						use_item_name = "change"
						if flg:
							match_management_instance.picked_number = idx
					else:
						use_item_name = "pass"
					response = make_response_ItemAction(match_management_instance.pre_guess, use_item_name, match_management_instance)
					# このコメントアウトはテスト用
					# response = {
					# 	"messageType": "requestItemAction-pass",
					# 	"body": {
					# 		"action": "pass"
					# 	}
					# }
					# response = json.dumps(response)
					await websocket.send(response)
				elif message_type == "itemActionResult-target":
					match_management_instance.used_target_item = True
					update_enemy_candidates_by_target(data, match_management_instance)
				# elif message_type == "itemActionResult-high-low":
				# 	match_management_instance.used_high_and_low_item = True
				elif message_type == "itemActionResult-shuffle":
					match_management_instance.used_shuffle_item = True
					match_management_instance.narrowed_candidates = match_management_instance.narrowed_candidates_shuffle
				elif message_type == "itemActionResult-change":
					match_management_instance.used_chenge_item = True
				elif message_type == "requestChallengeNumber":
					is_attack_tarn = False
					challenge_number = match_management_instance.pre_guess if match_management_instance.is_first else match_management_instance.narrowed_candidates[0]
					match_management_instance.is_first = False
					response = make_response_ChallengeNumber(challenge_number)
					await websocket.send(response)
				elif message_type == "opponentActionResult":
					receive_player_action(data, match_management_instance)
				elif message_type == "challengeResult":
					is_attack_tarn = False
					match_management_instance.update_narrowed_candidates(data)
				elif message_type == "roundResult":
					print("Round end-------------------------------")
					n_round += 1
					number = match_management_instance.pre_guess
					match_management_instance = MatchManagement()
					is_attack_tarn = True
					match_management_instance.initial_count()
					match_management_instance.pre_guess = number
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