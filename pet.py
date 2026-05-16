import sys
import os
import random
import time
from PyQt5.QtWidgets import QApplication, QLabel, QWidget, QMenu
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QPixmap, QImage

class DesktopPet(QWidget):
    def __init__(self):
        super().__init__()

        # 1. 초기 상태 설정 (알)
        self.pet_type = "알" 
        self.img_path = "assets/알.png"
        self.sleep_img_path = "assets/알.png" 
        self.words = ["나를 깨워줘!", "흔들흔들", "뭐가 나올까?", "우클릭해서 진화시켜줘!"]
        
        self.pet_width = 120
        self.pet_height = 120
        self.speed = 1
        self.direction = random.choice([-1, 1])
        
        # 애니메이션 관련 변수 (독수리용)
        self.anim_frame = 0
        self.eagle_imgs = ["assets/독수리모션1.png", "assets/독수리모션2.png"]
        
        # 2. 상태 변수
        self.is_jumping = False
        self.jump_speed = 15
        self.gravity = 1
        self.current_jump_v = 0
        self.is_sleeping = False
        self.last_interaction_time = time.time()
        self.msg_display_time = 0 

        # 3. 창 스타일 설정
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        self.jump_gap = 150 
        self.resize(self.pet_width + 50, self.pet_height + self.jump_gap)

        # 4. 구성 요소
        self.msg_label = QLabel("", self)
        self.msg_label.setAlignment(Qt.AlignCenter)
        self.msg_label.setStyleSheet("""
            background-color: white; border: 2px solid black; border-radius: 10px;
            padding: 5px; font-weight: bold; font-family: "Malgun Gothic";
        """)
        self.msg_label.setFixedWidth(120)
        self.msg_label.hide() 
        
        self.label = QLabel(self)
        self.label.setGeometry(0, self.jump_gap, self.pet_width, self.pet_height) 
        self.update_pet_image(self.img_path) 

        # 5. 화면 위치
        screen_geo = QApplication.primaryScreen().availableGeometry()
        self.screen_width = screen_geo.width()
        self.screen_height = screen_geo.height()
        self.ground_y = self.screen_height - self.pet_height - self.jump_gap + 35
        self.move(random.randint(100, self.screen_width - 150), self.ground_y)

        # 6. 메인 타이머
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_pet)
        self.timer.start(30)

    def update_pet_image(self, path):
        """이미지를 불러오고, 방향에 맞춰 좌우 반전을 적용하는 함수"""
        if os.path.exists(path):
            image = QImage(path)
            # 오른쪽으로 가고 있다면 이미지 좌우 반전
            if self.direction == 1:
                image = image.mirrored(True, False)
            
            pixmap = QPixmap.fromImage(image).scaled(self.pet_width, self.pet_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.label.setPixmap(pixmap)

    def evolve(self, choice):
        """각 캐릭터로 진화 및 잠자기 이미지 설정"""
        self.pet_type = choice
        self.speed = random.randint(3, 5)
        
        if choice == "멸치":
            self.img_path = "assets/멸치.png"; self.sleep_img_path = "assets/멸치_잠.png"
            self.words = ["파닥파닥!", "바다가 그리워", "수영 중~"]
        elif choice == "냥코":
            self.img_path = "assets/냥코1.png"; self.sleep_img_path = "assets/냥코1_잠.png"
            self.words = ["배고프다...", "야옹~", "심심해.."]
        elif choice == "새싹":
            self.img_path = "assets/새싹.png"; self.sleep_img_path = "assets/새싹_잠.png"
            self.words = ["광합성 중..☀️", "쑥쑥 자라라!"]
        elif choice == "나무":
            self.img_path = "assets/나무.png"; self.sleep_img_path = "assets/나무_잠.png"
            self.words = ["가지가 늘어났어!", "더 높이!"]
        elif choice == "세계수":
            self.img_path = "assets/세계수.png"; self.sleep_img_path = "assets/세계수_잠.png"
            self.words = ["나는 세상의 중심!", "공기가 맑아졌지?"]
        elif choice == "참새":
            self.img_path = "assets/참새.png"; self.sleep_img_path = "assets/참새_잠.png"
            self.words = ["짹짹!", "쌀알 맛있어!"]
        elif choice == "독수리":
            self.img_path = "assets/독수리모션1.png"; self.sleep_img_path = "assets/독수리_잠.png"
            self.words = ["하늘의 제왕!", "날개짓이 멋지지?"]
        
        self.update_pet_image(self.img_path)
        self.msg_label.setText(f"{choice} 탄생!")
        self.msg_label.show()
        self.msg_display_time = 100
        self.last_interaction_time = time.time()

    def wake_up(self):
        self.last_interaction_time = time.time()
        if self.is_sleeping:
            self.is_sleeping = False
            self.update_pet_image(self.img_path)
            self.msg_label.setText("깜짝이야!")
            self.msg_label.show()
            self.msg_display_time = 60

    def update_pet(self):
        current_time = time.time()
        
        # 10초 무반응 시 잠자기 (모든 캐릭터 공통)
        if current_time - self.last_interaction_time > 10: 
            if not self.is_sleeping:
                self.is_sleeping = True
                self.update_pet_image(self.sleep_img_path)
                self.msg_label.setText("ZZZ...💤")
                self.msg_label.move(0, self.jump_gap - 10)
                self.msg_label.show()
                self.msg_display_time = 100
            return 

        # 이동 및 벽 충돌 감지
        x = self.x() + (self.speed * self.direction)
        
        if x <= 0:
            self.direction = 1
            self.update_pet_image(self.img_path)
        elif x + self.pet_width >= self.screen_width:
            self.direction = -1
            self.update_pet_image(self.img_path)
        
        # 독수리 날갯짓 애니메이션 (깨어있을 때만)
        if self.pet_type == "독수리" and not self.is_sleeping:
            self.anim_frame += 1
            if self.anim_frame % 10 == 0:
                frame_idx = (self.anim_frame // 10) % 2
                self.img_path = self.eagle_imgs[frame_idx]
                self.update_pet_image(self.img_path)

        # 점프 및 말풍선 로직
        if not self.is_jumping and random.random() < 0.01:
            self.is_jumping = True
            self.current_jump_v = -self.jump_speed

        if self.msg_display_time <= 0 and random.random() < 0.003:
            self.msg_label.setText(random.choice(self.words))
            self.msg_label.move(0, self.jump_gap - 10)
            self.msg_label.show()
            self.msg_display_time = 90
        
        if self.msg_display_time > 0:
            self.msg_display_time -= 1
            if self.msg_display_time <= 0: self.msg_label.hide()

        y = self.y()
        if self.is_jumping:
            y += self.current_jump_v
            self.current_jump_v += self.gravity
            if y >= self.ground_y:
                y = self.ground_y; self.is_jumping = False; self.current_jump_v = 0
        else:
            y = self.ground_y
        self.move(x, y)

    def mousePressEvent(self, event):
        self.wake_up()
        if event.button() == Qt.RightButton:
            menu = QMenu()
            
            # 현재 상태에 따른 진화 메뉴
            if self.pet_type == "알":
                menu.addSection("진화 선택")
                e_myeolchi = menu.addAction("🐟 멸치")
                e_nyanko = menu.addAction("🐈 냥코")
                e_saessak = menu.addAction("🌱 새싹")
                e_sparrow = menu.addAction("🐦 참새")
            elif self.pet_type == "새싹":
                e_tree = menu.addAction("🌲 나무로 성장")
            elif self.pet_type == "나무":
                e_worldtree = menu.addAction("🌳 세계수로 진화")
            elif self.pet_type == "참새":
                e_eagle = menu.addAction("🦅 독수리로 진화")
            
            menu.addSeparator()
            quit_action = menu.addAction("종료")
            
            action = menu.exec_(event.globalPos())
            
            if action == quit_action:
                QApplication.quit()
            elif self.pet_type == "알":
                if action == e_myeolchi: self.evolve("멸치")
                elif action == e_nyanko: self.evolve("냥코")
                elif action == e_saessak: self.evolve("새싹")
                elif action == e_sparrow: self.evolve("참새")
            elif self.pet_type == "새싹" and action == e_tree: self.evolve("나무")
            elif self.pet_type == "나무" and action == e_worldtree: self.evolve("세계수")
            elif self.pet_type == "참새" and action == e_eagle: self.evolve("독수리")

    def enterEvent(self, event):
        self.wake_up()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    pet = DesktopPet()
    pet.show()
    sys.exit(app.exec_())