from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.uix.image import Image
from kivy.properties import StringProperty, ObjectProperty
from camera4kivy import Preview
from kivy.clock import Clock
import os
import requests
from jnius import autoclass
from android.permissions import request_permissions, Permission
from android.storage import primary_external_storage_path

# Android-specific classes
Environment = autoclass('android.os.Environment')
Context = autoclass('android.content.Context')
File = autoclass('java.io.File')

class CameraScreen(MDScreen):
    image_path = StringProperty('')
    internet_image = StringProperty('')

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.preview = None
        self.image_widget = None
        self.build_ui()
        # Request permissions on start
        request_permissions([
            Permission.CAMERA,
            Permission.WRITE_EXTERNAL_STORAGE,
            Permission.READ_EXTERNAL_STORAGE,
            Permission.INTERNET
        ])
        # Schedule internet image download
        Clock.schedule_once(self.download_image, 1)

    def build_ui(self):
        layout = MDBoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Camera preview
        self.preview = Preview(size_hint=(1, 0.6))
        layout.add_widget(self.preview)
        
        # Buttons
        capture_button = MDRaisedButton(
            text="Capture Photo",
            pos_hint={'center_x': 0.5},
            on_release=self.capture_photo
        )
        layout.add_widget(capture_button)
        
        # Image display for internet-downloaded image
        self.image_widget = Image(source='', size_hint=(1, 0.3))
        layout.add_widget(self.image_widget)
        
        self.add_widget(layout)

    def capture_photo(self, *args):
        # Define paths for local and external storage
        app_storage = Context.getExternalFilesDir(None).getAbsolutePath()
        local_path = os.path.join(app_storage, 'photo_local.jpg')
        external_path = os.path.join(
            primary_external_storage_path(),
            Environment.DIRECTORY_PICTURES,
            'KivyMDApp',
            'photo_external.jpg'
        )
        
        # Ensure external directory exists
        external_dir = os.path.dirname(external_path)
        if not os.path.exists(external_dir):
            os.makedirs(external_dir)
        
        # Capture to local storage
        self.preview.capture_photo(name='photo_local.jpg', location='private')
        # Capture to external storage
        self.preview.capture_photo(name='photo_external.jpg', subdir='KivyMDApp', location='shared')
        
        self.image_path = local_path
        print(f"Photo saved to local: {local_path}")
        print(f"Photo saved to external: {external_path}")

    def download_image(self, *args):
        try:
            # Download a sample image from the internet
            url = 'https://picsum.photos/200/300'
            response = requests.get(url)
            if response.status_code == 200:
                # Save to local storage
                app_storage = Context.getExternalFilesDir(None).getAbsolutePath()
                internet_image_path = os.path.join(app_storage, 'internet_image.jpg')
                with open(internet_image_path, 'wb') as f:
                    f.write(response.content)
                self.internet_image = internet_image_path
                self.image_widget.source = internet_image_path
                print(f"Internet image saved to: {internet_image_path}")
        except Exception as e:
            print(f"Error downloading image: {e}")

class CameraApp(MDApp):
    def build(self):
        return CameraScreen()

if __name__ == '__main__':
    CameraApp().run()