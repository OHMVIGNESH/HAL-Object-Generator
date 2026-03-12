# MedGPT Object Generator - Component Code Description Generator

## Running on Windows

### Step 1: Install Requirements

Open Command Prompt or PowerShell and run:

```
pip install -r requirements.txt
```

### Step 2: Copy the medgpt_v1.1 Library into Arduino Libraries Folder

Copy the `medgpt_v1.1` folder into your Arduino libraries directory:

```
C:\Users\<YourUsername>\Documents\Arduino\libraries\
```

After copying, the path should look like:

```
C:\Users\<YourUsername>\Documents\Arduino\libraries\medgpt_v1.1\
```

### Step 3: Set Your Anthropic API Key

Set the `ANTHROPIC_API_KEY` environment variable before running the app:

```
set ANTHROPIC_API_KEY=your_api_key_here
```

### Step 4: Run the App

```
streamlit run "component code description generator.py"
```

### Step 5: Using the App

After the app opens in your browser:

1. In the URL tab, navigate to **Custom Components** → **Manual Entry** → **Select Existing Toml** section to generate the object
2. Choose your TOML file to generate the `.h` and `.cpp` files
3. Generate the test `.ino` code
4. Copy the generated files and test with Arduino IDE

> **Note:** The **Compile and Upload** feature is for Linux only — compile and upload on Windows is not implemented yet. Use Arduino IDE to compile and upload your sketch manually.
