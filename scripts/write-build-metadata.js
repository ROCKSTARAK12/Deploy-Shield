const fs = require("fs");
const release = JSON.parse(fs.readFileSync("release.json", "utf8"));
release.commit = process.env.CODEBUILD_RESOLVED_SOURCE_VERSION || "local-artifact";
fs.writeFileSync("release.json", JSON.stringify(release, null, 2) + String.fromCharCode(10));
