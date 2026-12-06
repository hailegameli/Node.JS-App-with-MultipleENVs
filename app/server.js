const express = require('express');
const mysql = require('mysql2/promise');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json());

const db = mysql.createPool({
    host: process.env.DB_HOST,
    port: process.env.DB_PORT || 3306,
    user: process.env.DB_USER,
    password: process.env.DB_PASSWORD,
    database: process.env.DB_NAME,
    waitForConnections: true,
    connectionLimit: 10,
    allowPublicKeyRetrieval: true
});

app.get('/', (req, res) => {
    res.send('Hello from Node.js application!');
});

app.get('/visits', async (req, res) => {
    try {
        const [rows] = await db.query(
            'SELECT * FROM visits ORDER BY id DESC'
        );

        res.json(rows);
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: 'Database query failed' });
    }
});

app.post('/visits', async (req, res) => {
    try {
        const [result] = await db.execute(
            'INSERT INTO visits (application, message) VALUES (?, ?)',
            ['Node.js', req.body.message || 'Hello from Node.js']
        );

        res.status(201).json({
            message: 'Record inserted successfully',
            id: result.insertId
        });
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: 'Database insert failed' });
    }
});

async function startServer() {
    try {
        await db.query('SELECT 1');

        app.listen(PORT, '0.0.0.0', () => {
            console.log(`Node.js running on port ${PORT}`);
            console.log('Connected to MySQL');
        });
    } catch (error) {
        console.error('MySQL connection failed:', error);
        process.exit(1);
    }
}

startServer();
