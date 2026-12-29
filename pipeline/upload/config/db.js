// THE CONNECTION TO MONGODB ATLAS.
// The address and password are in .env in the project folder, never in the code.
const path = require("node:path");
const mongoose = require("../mongoose");

const ROOT = path.join(__dirname, "..", "..", ".."); // the project folder

async function connect() {
  try {
    process.loadEnvFile(path.join(ROOT, ".env")); // puts the lines of .env into process.env
  } catch {
    throw new Error("There is no .env file. Copy .env.example to .env and put the password in it.");
  }

  const address = process.env.MONGODB_URI;
  if (!address || address.includes("<db_password>")) {
    throw new Error("Put the real password in .env, in place of <db_password>.");
  }

  await mongoose.connect(address, {
    dbName: process.env.MONGODB_DB || "sociality",
    serverSelectionTimeoutMS: 10000, // give up after 10 seconds instead of waiting forever
    compressors: ["zlib"], // smaller traffic, which helps on a slow connection
  });
  console.log(`MongoDB connected (database ${mongoose.connection.name})`);
}

const disconnect = () => mongoose.disconnect();

module.exports = { connect, disconnect, ROOT };
