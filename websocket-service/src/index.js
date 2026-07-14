const express = require('express');
const http = require('http');
const socketIo = require('socket.io');
const { createClient } = require('redis');
const jwt = require('jsonwebtoken');
require('dotenv').config({ path: '../.env' });

const app = express();
const server = http.createServer(app);
const io = socketIo(server, {
  cors: {
    origin: process.env.ALLOWED_ORIGINS ? process.env.ALLOWED_ORIGINS.split(',') : "http://localhost:3000",
    methods: ["GET", "POST"],
    credentials: true
  }
});

const PORT = process.env.WEBSOCKET_PORT || 8001;
const JWT_SECRET = process.env.JWT_SECRET_KEY || "super_secret_jwt_signing_key_change_me_in_production";
const REDIS_URL = process.env.REDIS_URL || "redis://localhost:6379/0";
const PUB_SUB_CHANNEL = process.env.REDIS_PUB_SUB_CHANNEL || "enterprise-ai-notifications";

io.use((socket, next) => {
  const token = socket.handshake.auth.token;
  if (!token) {
    return next(new Error("Authentication error: No token provided."));
  }

  try {
    const decoded = jwt.verify(token, JWT_SECRET);
    socket.user = decoded;
    next();
  } catch (err) {
    console.error("JWT verify failed for socket connection:", err.message);
    return next(new Error("Authentication error: Invalid or expired token."));
  }
});

io.on('connection', (socket) => {
  const userId = socket.user.sub;
  console.log(`User connected via WebSockets: UserID ${userId} | SocketID ${socket.id}`);

  socket.join(`user:${userId}`);

  socket.on('disconnect', () => {
    console.log(`User disconnected: SocketID ${socket.id}`);
  });
});

const redisSubscriber = createClient({ url: REDIS_URL });

async function initRedis() {
  try {
    await redisSubscriber.connect();
    console.log("Connected to Redis pub/sub client.");

    await redisSubscriber.subscribe(PUB_SUB_CHANNEL, (message) => {
      console.log(`Received redis message from pub/sub: ${message}`);
      try {
        const payload = JSON.parse(message);
        const targetUser = payload.user_id;
        const eventName = payload.event || "notification";
        const data = payload.data || {};

        if (targetUser) {
          io.to(`user:${targetUser}`).emit(eventName, data);
          console.log(`Emitted event ${eventName} to user room user:${targetUser}`);
        } else {
          io.emit(eventName, data);
          console.log(`Broadcasted event ${eventName} to all connected clients.`);
        }
      } catch (err) {
        console.error("Error parsing Pub/Sub message:", err);
      }
    });
  } catch (err) {
    console.error("Redis Pub/Sub init error:", err);
    console.log("Websocket service will run, but live updates won't receive redis trigger packets.");
  }
}

app.get('/health', (req, res) => {
  res.json({ status: "running", port: PORT });
});

server.listen(PORT, () => {
  console.log(`WebSocket notification engine listening on port ${PORT}`);
  initRedis();
});