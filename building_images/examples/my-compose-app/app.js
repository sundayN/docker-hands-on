const express = require('express');
const { MongoClient } = require('mongodb');

const app = express();
const port = process.env.PORT || 3000;
const mongoUrl = process.env.MONGO_URL || 'mongodb://mongo:27017';

app.get('/', async (req, res) => {
  let client;
  try {
    client = await MongoClient.connect(mongoUrl);
    const db = client.db('test');
    const collection = db.collection('visits');
    
    await collection.updateOne(
      { id: 'counter' },
      { $inc: { count: 1 } },
      { upsert: true }
    );
    
    const result = await collection.findOne({ id: 'counter' });
    
    res.send(`<h1>Hello from Docker Compose!</h1><p>You've visited this page ${result.count} times.</p>`);
  } catch (err) {
    res.send(`<h1>Error</h1><p>${err.message}</p>`);
  } finally {
    if (client) client.close();
  }
});

app.listen(port, () => {
  console.log(`App listening at http://localhost:${port}`);
});
