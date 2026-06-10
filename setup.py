from setuptools import setup, find_packages

setup(
    name='wechat-emotion-thermometer',
    version='1.0.0',
    description='微信聊天情绪温度计 - 社交关系预警系统',
    author='52pojie01',
    packages=find_packages(),
    install_requires=[
        'click>=8.0',
        'jinja2>=3.0',
    ],
    entry_points={
        'console_scripts': [
            'emotion=emotion_temp.cli:cli',
        ],
    },
    python_requires='>=3.10',
)
