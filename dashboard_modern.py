import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QScrollArea, QFrame, 
                             QLineEdit, QListWidget, QListWidgetItem, QSplitter)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

# ==============================================================================
# 📚 بخش دانشنامه (DOCUMENTATION DATA)
# اینجا قلب تپنده داشبورده. برای اضافه کردن دستور جدید، فقط به لیست‌های زیر اضافه کن.
# ==============================================================================
DOCS_DATA = {
    "🦾 ابزار اختصاصی (Robotctl)": [
        {
            "title": "ترتیب کار با ابزار (Workflow)",
            "cmd": "init ➔ new-pkg ➔ new-node ➔ sync ➔ build ➔ run",
            "desc": "همیشه این ترتیب رو رعایت کن. اول ورک‌اسپیس می‌سازی، بعد پکیج، بعد نود. قبل از بیلد کردن حتماً سینک کن تا فایل‌های CMake آپدیت بشن.",
            "example": "رعایت این ترتیب از ۹۰٪ ارورها جلوگیری می‌کنه."
        },
        {
            "title": "ساخت ورک‌اسپیس",
            "cmd": "robotctl init [project_name]",
            "desc": "این دستور یه پوشه `ws` و یه فایل `robot.yaml` (مغز پروژه) می‌سازه. کل ساختار پروژه‌ت رو آماده می‌کنه.",
            "example": "robotctl init my_robot"
        },
        {
            "title": "ساخت پکیج جدید",
            "cmd": "robotctl new-pkg [pkg_name] --type cpp/python",
            "desc": "یه ماژول جدید (مثلاً برای کنترل موتور یا پردازش تصویر) می‌سازه و به robot.yaml اضافه می‌کنه.",
            "example": "robotctl new-pkg vision_pkg --type cpp"
        },
        {
            "title": "ساخت نود جدید",
            "cmd": "robotctl new-node [pkg_name] [node_name]",
            "desc": "فایل C++ یا پایتون نود رو می‌سازه و به صورت خودکار به CMakeLists.txt و robot.yaml اضافه‌ش می‌کنه.",
            "example": "robotctl new-node vision_pkg camera_node"
        },
        {
            "title": "همگام‌سازی (Sync)",
            "cmd": "robotctl sync",
            "desc": "وقتی robot.yaml رو دستی تغییر میدی (مثلاً کتابخونه جدیدی اضافه می‌کنی)، باید این رو بزنی تا CMakeLists.txt و package.xml آپدیت بشن.",
            "example": "robotctl sync"
        },
        {
            "title": "تشخیص خودکار وابستگی‌ها",
            "cmd": "robotctl auto-deps [pkg_name]",
            "desc": "کدهای C++ تو رو اسکن می‌کنه، می‌فهمه چه کتابخونه‌هایی (مثل std_msgs) include کردی و خودکار به robot.yaml اضافه‌شون می‌کنه.",
            "example": "robotctl auto-deps vision_pkg"
        },
        {
            "title": "بیلد کردن (کامپایل)",
            "cmd": "robotctl build",
            "desc": "کدهای C++ رو تبدیل به فایل اجرایی می‌کنه (دقیقاً همون کار colcon build). اگر ارور بده، یعنی کدت یا CMakeLists مشکل داره.",
            "example": "robotctl build"
        },
        {
            "title": "اجرای نود",
            "cmd": "robotctl run [node_name] [args]",
            "desc": "نود رو اجرا می‌کنه. اگر آرگومان داشته باشه (مثل --ros-args) بهش پاس میده.",
            "example": "robotctl run camera_node"
        },
        {
            "title": "ساخت فایل لانچ هوشمند (Dynamic Launch)",
            "cmd": "robotctl gen-launch [pkg_name] [node_name] --urdf [file.urdf]",
            "desc": "این دستور فایل URDF ربات را می‌خواند، تعداد و نام مفاصل (joints) را خودکار پیدا می‌کند و یک فایل لانچ می‌سازد که Gazebo، ربات، نود C++ و پل‌های ارتباطی تمام مفاصل را با هم اجرا می‌کند.",
            "example": "robotctl gen-launch arm3_pkg arm3_controller --urdf arm3.urdf"
        },
        
    ],
    "🤖 دستورات عمومی ROS 2": [
        {
            "title": "مشاهده نودها",
            "cmd": "ros2 node list",
            "desc": "لیست تمام نودهایی که الان در حال اجرا هستن رو نشون میده. اگه نودی که ران کردی اینجا نبود، یعنی کرش کرده یا بسته شده.",
            "example": "ros2 node list"
        },
        {
            "title": "مشاهده تاپیک‌ها",
            "cmd": "ros2 topic list",
            "desc": "لیست تمام کانال‌های ارتباطی (تاپیک‌ها) رو نشون میده. اینجا می‌تونی ببینی دوربینت چه تاپیکی داره.",
            "example": "ros2 topic list"
        },
        {
            "title": "شنود یک تاپیک",
            "cmd": "ros2 topic echo [topic_name]",
            "desc": "دیتای در حال عبور از یه تاپیک رو نشون میده. برای دیباگ کردن اینکه دوربین دیتا می‌فرسته یا نه فوق‌العاده‌ست.",
            "example": "ros2 topic echo /camera/image_raw"
        }
        
    ],

    
    "🌍 شبیه‌ساز Gazebo": [
        {
            "title": "اجرای محیط خالی",
            "cmd": "gz sim --render-engine ogre empty.sdf",
            "desc": "یه محیط خالی رو باز می‌کنه. پارامتر ogre برای سیستم‌هایی هست که کارت گرافیکشون با نسخه جدید گزیبو مشکل داره.",
            "example": "gz sim --render-engine ogre empty.sdf"
        },
        {
            "title": "آوردن ربات به محیط (Spawn)",
            "cmd": "ros2 run ros_gz_sim create -name [name] -file [path.urdf]",
            "desc": "فایل اسکلت ربات (URDF) رو می‌خونه و اون رو توی محیط شبیه‌ساز قرار میده.",
            "example": "ros2 run ros_gz_sim create -name robot1 -file my_robot.urdf"
        },
        {
            "title": "ساخت پل ارتباطی",
            "cmd": "ros2 run ros_gz_bridge parameter_bridge [topic]@[ros_type]@[gz_type]",
            "desc": "ROS 2 و Gazebo زبان‌های متفاوتی دارن. این دستور یه مترجم بینشون می‌سازه تا بتونن پیام رد و بدل کنن.",
            "example": "ros2 run ros_gz_bridge parameter_bridge /cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist"
        }
    ],
    "🦾 MoveIt 2 (حرکت بازو)": [
    {
        "title": "ساخت نود حرکت با MoveIt2",
        "cmd": "robotctl add-moveit [pkg_name] [node_name]",
        "desc": "تمپلیت رسمی و استاندارد C++ برای MoveIt2 می‌سازه. با این نود، بازو رو به مختصات (X, Y, Z) می‌فرستی و MoveIt خودش مسیر رو پلن می‌کنه.",
        "example": "robotctl add-moveit arm_controller move_arm_node"
    },
    {
        "title": "اجرای هسته MoveIt",
        "cmd": "ros2 launch [robot]_moveit_config move_group.launch.py",
        "desc": "مغز متفکر حرکت بازو رو روشن می‌کنه. این نود معادلات پیچیده کینماتیک (IK) رو حل می‌کنه تا بازو بدون برخورد به هدف برسه.",
        "example": "ros2 launch my_arm_moveit_config move_group.launch.py"
    },
    {
        "title": "محیط بصری RViz",
        "cmd": "ros2 run rviz2 rviz2",
        "desc": "محیط سه‌بعدی برای دیدن وضعیت ربات، سنسورها و برنامه‌ریزی مسیر حرکت بازو.",
        "example": "ros2 run rviz2 rviz2"
    }
    ],
    "👁️ بینایی ماشین (Computer Vision)": [
    {
        "title": "ساخت نود پردازش تصویر (OpenCV)",
        "cmd": "robotctl add-cv [pkg_name] [node_name]",
        "desc": "یه تمپلیت کامل C++ می‌سازه که توش cv_bridge و OpenCV به هم وصل شدن. وابستگی‌ها رو خودکار به robot.yaml و CMakeLists اضافه می‌کنه. تو فقط کافیه کد الگوریتمت رو وسطش بنویسی.",
        "example": "robotctl add-cv vision_pkg camera_node"
    },
    {
        "title": "کالیبراسیون دوربین (Camera Calibration)",
        "cmd": "robotctl new-calibration",
        "desc": "یه پوشه با اسکریپت و راهنمای کامل برای کالیبره کردن دوربین می‌سازه. کالیبراسیون برای تبدیل تصویر 2D به مختصات دقیق 3D (مثل پیدا کردن مکان لیوان) حیاتیه.",
        "example": "robotctl new-calibration"
    }
    ],
    "🧩 پیام‌های سفارشی (Interfaces)": [
    {
        "title": "ساخت پیام سفارشی (Custom Message)",
        "cmd": "robotctl new-msg [pkg_name] [msg_name]",
        "desc": "یه پکیج از نوع Interface می‌سازه و تمام تنظیمات پیچیده CMake و package.xml برای تولید پیام‌های سفارشی رو خودکار انجام می‌ده. بعد از ساخت، فقط فایل msg رو باز کن و متغیرها رو تعریف کن.",
        "example": "robotctl new-msg my_interfaces RobotState"
    },
    {
        "title": "چرا پیام سفارشی؟",
        "cmd": "-",
        "desc": "پیام‌های آماده ROS (مثل std_msgs) فقط دیتاهای ساده دارن. برای فرستادن اطلاعات پیچیده (مثل وضعیت مفاصل بازو یا مختصات دوربین) باید ساختار خودت رو تعریف کنی.",
        "example": "float64 position\nfloat64 velocity"
    }
    ],
    
}

# ==============================================================================
# 🎨 استایل‌های ظاهری (شبیه به محیط‌های مدرن مثل VS Code)
# ==============================================================================
STYLESHEET = """
QMainWindow { background-color: #1e1e1e; }
QWidget { color: #d4d4d4; font-family: "Tahoma", "Segoe UI"; }
QListWidget {
    background-color: #252526; border: none; outline: 0; padding-top: 10px;
}
QListWidget::item {
    padding: 12px; border-radius: 5px; margin: 4px 10px; font-size: 13px; font-weight: bold;
}
QListWidget::item:selected { background-color: #37373d; color: #4FC1FF; }
QLineEdit {
    background-color: #3c3c3c; color: white; border: 1px solid #555;
    border-radius: 5px; padding: 8px; font-size: 14px; margin: 10px;
}
QFrame.DocCard {
    background-color: #2d2d2d; border-radius: 8px; border: 1px solid #3c3c3c;
}
QFrame.DocCard:hover { border: 1px solid #007ACC; background-color: #333333; }
QLabel.CardTitle { color: #4FC1FF; font-size: 16px; font-weight: bold; }
QLabel.CardCmd { 
    color: #CE9178; font-family: "Consolas", monospace; font-size: 14px; 
    background-color: #1e1e1e; padding: 6px; border-radius: 4px;
}
QLabel.CardDesc { color: #D4D4D4; font-size: 13px; }
QLabel.CardExample { color: #6A9955; font-family: "Consolas", monospace; font-size: 12px; }
"""

class DocCard(QFrame):
    def __init__(self, data):
        super().__init__()
        self.setProperty("class", "DocCard")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft) # کل کارت راست‌چین
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # عنوان
        title = QLabel(data["title"])
        title.setProperty("class", "CardTitle")
        layout.addWidget(title)
        
        # دستور (انگلیسی، چپ‌چین)
        cmd = QLabel(data["cmd"])
        cmd.setProperty("class", "CardCmd")
        cmd.setLayoutDirection(Qt.LayoutDirection.LeftToRight) 
        cmd.setWordWrap(True)
        layout.addWidget(cmd)
        
        # توضیحات (فارسی، راست‌چین)
        desc = QLabel(data["desc"])
        desc.setProperty("class", "CardDesc")
        desc.setWordWrap(True)
        layout.addWidget(desc)
        
        # مثال
        if data.get("example"):
            ex = QLabel(f"مثال: {data['example']}")
            ex.setProperty("class", "CardExample")
            ex.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
            ex.setWordWrap(True)
            layout.addWidget(ex)

class DocDashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📚 دانشنامه جامع رباتیک (Documentation)")
        self.resize(1000, 750)
        self.setStyleSheet(STYLESHEET)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft) # کل پنجره راست‌چین
        
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ---------------- سایدبار ----------------
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(250)
        for category in DOCS_DATA.keys():
            self.sidebar.addItem(QListWidgetItem(category))
        self.sidebar.currentRowChanged.connect(self.load_category)
        
        # ---------------- پنل اصلی ----------------
        panel = QWidget()
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(20, 20, 20, 20)
        
        self.header = QLabel("لطفا یک دسته‌بندی را انتخاب کنید")
        self.header.setFont(QFont("Tahoma", 18, QFont.Weight.Bold))
        self.header.setStyleSheet("color: white;")
        panel_layout.addWidget(self.header)
        
        # بخش جستجو
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText("🔍 جستجوی دستور یا توضیحات...")
        self.search_box.textChanged.connect(self.filter_cards)
        panel_layout.addWidget(self.search_box)
        
        # اسکرول برای کارت‌ها
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background-color: #1e1e1e; }")
        
        self.cards_container = QWidget()
        self.cards_container.setStyleSheet("background-color: #1e1e1e;")
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.cards_layout.setSpacing(15)
        self.scroll.setWidget(self.cards_container)
        
        panel_layout.addWidget(self.scroll)
        
        main_layout.addWidget(panel, 1)
        main_layout.addWidget(self.sidebar)

        self.current_cards = [] # برای ذخیره کارت‌ها جهت جستجو
        self.sidebar.setCurrentRow(0) # انتخاب تب اول

    def load_category(self, index):
        if index < 0: return
        category = self.sidebar.item(index).text()
        self.header.setText(f"راهنمای {category}")
        self.search_box.clear()
        
        # پاکسازی کارت‌های قبلی
        for i in reversed(range(self.cards_layout.count())): 
            widget = self.cards_layout.itemAt(i).widget()
            if widget: widget.setParent(None)
            
        self.current_cards = []
        
        # ساخت کارت‌های جدید
        for item in DOCS_DATA[category]:
            card = DocCard(item)
            self.cards_layout.addWidget(card)
            self.current_cards.append((card, item))

    def filter_cards(self, text):
        text = text.lower()
        for card, data in self.current_cards:
            # اگر متن جستجو توی عنوان، دستور یا توضیحات بود، نشون بده. وگرنه مخفی کن.
            if (text in data["title"].lower() or 
                text in data["cmd"].lower() or 
                text in data["desc"].lower()):
                card.show()
            else:
                card.hide()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DocDashboard()
    window.show()
    sys.exit(app.exec())