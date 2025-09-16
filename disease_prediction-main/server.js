const express = require('express');
const path = require('path');
const bodyParser = require('body-parser');
const { spawn } = require('child_process');
const fs = require('fs');

console.log('Starting server.js...');

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(bodyParser.json());
app.use(express.static(path.join(__dirname, 'Project')));

// Serve main page
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'Project', 'project.html'));
});

// Serve symptom input page
app.get('/main', (req, res) => {
    res.sendFile(path.join(__dirname, 'Project', 'main.html'));
});
// Serve symptom input page (after login)
app.get('/main1', (req, res) => {
    res.sendFile(path.join(__dirname, 'Project', 'main1.html'));
});
// Serve login page
app.get('/login', (req, res) => {
    res.sendFile(path.join(__dirname, 'Project', 'login.html'));
});

// Serve signup page
app.get('/signup', (req, res) => {
    res.sendFile(path.join(__dirname, 'Project', 'signup.html'));
});

// Handle signup
app.post('/signup', (req, res) => {
    const userData = req.body;
    console.log('User Data:', userData);
    if (userData) {
        res.status(200).json({ message: 'Account created successfully!' });
    } else {
        res.status(500).json({ error: 'Failed to create account' });
    }
});

app.post('/predict', (req, res) => {
    const symptoms = req.body.symptoms ? req.body.symptoms.split(',').map(s => s.trim()) : [];
    console.log('Received symptoms:', symptoms);
    const jsonArg = JSON.stringify({ symptoms });
    console.log('JSON argument:', jsonArg);

    // Use the explicit path to predict.py
    const predictPyPath = 'C:\\Users\\apoor\\OneDrive\\Desktop\\se\\ml_model\\predict.py';
    console.log('Predict.py path:', predictPyPath);

    // Verify the file exists before spawning
    if (!fs.existsSync(predictPyPath)) {
        console.error('predict.py does not exist at:', predictPyPath);
        return res.status(500).json({ error: `predict.py not found at ${predictPyPath}` });
    }

    const pythonProcess = spawn('C:\\Users\\apoor\\Anaconda3\\python.exe', [predictPyPath, jsonArg], {
        cwd: 'C:\\Users\\apoor\\OneDrive\\Desktop\\se\\ml_model' // Set working directory explicitly
    });
    let output = '';
    let errorOutput = '';

    pythonProcess.stdout.on('data', (data) => {
        output += data.toString();
        console.log('Python stdout:', data.toString());
    });

    pythonProcess.stderr.on('data', (data) => {
        errorOutput += data.toString();
        console.log('Python stderr:', data.toString());
    });

    pythonProcess.on('error', (error) => {
        console.error('Spawn error:', error.message);
        res.status(500).json({ error: `Failed to spawn Python process: ${error.message}` });
    });

    pythonProcess.on('close', (code) => {
        console.log('Python exit code:', code);
        console.log('Python output:', output);
        fs.writeFileSync('python_output.log', output + '\n---\n' + errorOutput);
        if (code === 0) {
            try {
                const cleanedOutput = output.trim();
                console.log('Cleaned output:', cleanedOutput);
                if (!cleanedOutput) {
                    throw new Error('Empty output from Python script');
                }
                const result = JSON.parse(cleanedOutput);
                res.json(result);
            } catch (error) {
                console.error('Parse error:', error.message);
                res.status(500).json({ error: 'Error parsing prediction result: ' + error.message });
            }
        } else {
            console.error('Python error output:', errorOutput);
            res.status(500).json({ error: `Python script error: ${errorOutput}` });
        }
    });
});

// Start server
app.listen(PORT, (err) => {
    if (err) {
        console.error('Failed to start server:', err);
        return;
    }
    console.log(`Server running on http://localhost:${PORT}`);
});