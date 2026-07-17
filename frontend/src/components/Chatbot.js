import * as React from "react";
import MarkChatUnreadIcon from "@mui/icons-material/MarkChatUnread";
import SendIcon from "@mui/icons-material/Send";
import { IconButton, Box, Typography, Button, Card, CardContent } from "@mui/material";
import CancelIcon from "@mui/icons-material/Cancel";
import MinimizeIcon from "@mui/icons-material/Minimize";
import axios from "../utils/helper";
import { useSelector } from "react-redux";

function Chatbot() {
  const auth = useSelector((state) => state.auth);
  const [message, setMessage] = React.useState("");
  const [isBotVisible, setIsBotVisible] = React.useState(false);
  const [isMinimized, setIsMinimized] = React.useState(false);
  const [messages, setMessages] = React.useState([
    { msg: "Hi! I'm Foodie, your personal food assistant. I can help you find the perfect meal. What would you like today?", tag: "bot" },
  ]);
  const [isTyping, setIsTyping] = React.useState(false);
  const [sessionId, setSessionId] = React.useState(null);
  const [mode, setMode] = React.useState("ask");

  const messagesEndRef = React.useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  React.useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!message || message.length < 2) return;

    const userMsg = message;
    setMessages(prev => [...prev, { msg: userMsg, tag: "user" }]);
    setMessage("");
    setIsTyping(true);

    try {
      const res = await axios.post(`/chat/message`, {
        message: userMsg,
        mode: mode,
        session_id: sessionId
      });
      console.log("FULL RESPONSE:", JSON.stringify(res.data.data, null, 2));

      setIsTyping(false);

      const responseData = res.data.data;
      const { reply, parsed_items, meal_complete, session_id } = responseData;

      if (session_id) setSessionId(session_id);

      setMessages(prev => [...prev, {
        msg: reply || "I'm here to help!",
        tag: "bot",
        parsedItems: parsed_items,
        mealComplete: meal_complete
      }]);
    } catch (error) {
      console.error("Chatbot API call failed:", error);
      setIsTyping(false);
      setMessages(prev => [...prev, {
        msg: "I'm having trouble understanding. Could you try again?",
        tag: "bot"
      }]);
    }
  };

  const handleQuickReply = async (quickMsg) => {
    setMessage(quickMsg);
    setTimeout(() => {
      const form = document.querySelector('.chatbot__inputArea form');
      if (form) {
        form.dispatchEvent(new Event('submit', { bubbles: true }));
      }
    }, 100);
  };

  const switchMode = (newMode) => {
    setMode(newMode);
    setMessages(prev => [...prev, {
      msg: newMode === "build"
        ? "Let's build your custom meal! What are you in the mood for?"
        : "I'm in ask mode. What would you like to know?",
      tag: "bot"
    }]);
  };

  const quickReplies = [
    "What's popular?",
    "Show breakfast items",
    "Show lunch items",
    "Show dinner items",
    "Vegetarian options",
  ];

  return (
    <>
      <div
        className="chatbot"
        onClick={() => setIsBotVisible(true)}
        style={{ display: isBotVisible ? 'none' : 'flex' }}
      >
        <MarkChatUnreadIcon />
      </div>

      {isBotVisible && (
        <div
          className="chatbot__container"
          style={{ transform: isMinimized ? 'translateY(calc(100% - 60px))' : 'translateY(0)' }}
        >
          <div className="chatbot__header">
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <div
                style={{
                  width: 36,
                  height: 36,
                  borderRadius: '50%',
                  background: '#00C4B4',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center'
                }}
              >
                <span style={{ color: 'white', fontSize: '1.2rem' }}>🤖</span>
              </div>
              <div>
                <h6 style={{ margin: 0, color: 'white', fontSize: '1rem' }}>Foodie</h6>
                <small style={{ opacity: 0.75 }}>AI Assistant</small>
              </div>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <IconButton size="small" onClick={() => setIsMinimized(!isMinimized)} sx={{ color: 'white', p: 0.5 }}>
                <MinimizeIcon />
              </IconButton>
              <IconButton size="small" onClick={() => setIsBotVisible(false)} sx={{ color: 'white', p: 0.5 }}>
                <CancelIcon />
              </IconButton>
            </div>
          </div>

          {!isMinimized && (
            <>
              <div className="chatbot__modeSwitch">
                <button
                  className={`chatbot__modeBtn ${mode === "ask" ? "active" : ""}`}
                  onClick={() => switchMode("ask")}
                >
                  Ask
                </button>
                <button
                  className={`chatbot__modeBtn ${mode === "build" ? "active" : ""}`}
                  onClick={() => switchMode("build")}
                >
                  Build Meal
                </button>
              </div>

              <div className="chatbot__body">
                {messages.map(({ msg, tag, parsedItems, mealComplete }, index) => (
                  <React.Fragment key={index}>
                    {tag === "bot" ? (
                      <div className="chatbot__botMsg">
                        <Typography variant="body2">{msg}</Typography>
                        {parsedItems && parsedItems.length > 0 && (
                          <Box sx={{ mt: 2, display: 'flex', flexDirection: 'column', gap: 1 }}>
                            {parsedItems.map((item, i) => (
                              <Card key={i} sx={{ maxWidth: 200, bgcolor: '#f5f5f5' }}>
                                <CardContent sx={{ p: 1.5, '&:last-child': { pb: 1.5 } }}>
                                  <Typography variant="subtitle2" color="primary">
                                    {item.menu_item?.name}
                                  </Typography>
                                  <Typography variant="caption">
                                    ₹{item.menu_item?.price}
                                  </Typography>
                                </CardContent>
                              </Card>
                            ))}
                          </Box>
                        )}
                      </div>
                    ) : (
                      <div className="chatbot__userMsg">
                        <Typography variant="body2">{msg}</Typography>
                      </div>
                    )}
                  </React.Fragment>
                ))}

                {isTyping && (
                  <div className="chatbot__typing">
                    <div className="chatbot__typingDot"></div>
                    <div className="chatbot__typingDot"></div>
                    <div className="chatbot__typingDot"></div>
                  </div>
                )}
                <div ref={messagesEndRef} />
              </div>

              <div className="chatbot__suggestions">
                {quickReplies.map((reply, index) => (
                  <button key={index} className="chatbot__chip" onClick={() => handleQuickReply(reply)}>
                    {reply}
                  </button>
                ))}
              </div>

              <div className="chatbot__inputArea">
                <input
                  autoFocus
                  placeholder={mode === "build" ? "Describe your meal..." : "Ask Foodie anything..."}
                  type="text"
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSubmit(e)}
                />
                <IconButton onClick={handleSubmit} sx={{ color: 'white', bgcolor: '#1A73E8', borderRadius: '50%', width: 42, height: 42 }}>
                  <SendIcon />
                </IconButton>
              </div>
            </>
          )}
        </div>
      )}
    </>
  );
}

export default Chatbot;
