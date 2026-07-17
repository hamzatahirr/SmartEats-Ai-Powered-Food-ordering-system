import * as React from "react";
import PropTypes from "prop-types";
import Tabs from "@mui/material/Tabs";
import Tab from "@mui/material/Tab";
import Typography from "@mui/material/Typography";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import IconButton from "@mui/material/IconButton";
import Card from "@mui/material/Card";
import CardContent from "@mui/material/CardContent";
import GridView from "./Gridview";
import Copyright from "./Copyright";
import { useSelector } from "react-redux";
import { useAction } from "../state/actions/index.action";
import SendIcon from "@mui/icons-material/Send";
import axios from "../utils/helper";

function TabPanel(props) {
  const { children, value, index, ...other } = props;

  return (
    <div
      role="tabpanel"
      className="tabs_tabpanel"
      hidden={value !== index}
      id={`simple-tabpanel-${index}`}
      aria-labelledby={`simple-tab-${index}`}
      {...other}
    >
      {value === index && (
        <Box sx={{ p: 3 }}>
          {children}
        </Box>
      )}
    </div>
  );
}

TabPanel.propTypes = {
  children: PropTypes.node,
  index: PropTypes.number.isRequired,
  value: PropTypes.number.isRequired,
};

function a11yProps(index) {
  return {
    id: `simple-tab-${index}`,
    "aria-controls": `simple-tabpanel-${index}`,
  };
}

function BuildMealChat() {
  const [messages, setMessages] = React.useState([
    { msg: "Hi! I'm Foodie, your personal food assistant. What are you in the mood for today?", tag: "bot" },
  ]);
  const [input, setInput] = React.useState("");
  const [isTyping, setIsTyping] = React.useState(false);
  const [sessionId, setSessionId] = React.useState(null);
  const [buildState, setBuildState] = React.useState({
    step: 0,
    mood: "",
    cuisine: "",
    dietary: "",
    items: []
  });
  
  const messagesEndRef = React.useRef(null);

  React.useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;
    
    const userMsg = input;
    setMessages(prev => [...prev, { msg: userMsg, tag: "user" }]);
    setInput("");
    setIsTyping(true);

    try {
      const res = await axios.post(`/chat/message`, {
        message: userMsg,
        mode: "build",
        session_id: sessionId,
      });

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
      setIsTyping(false);
      setMessages(prev => [...prev, { 
        msg: "I'm having trouble understanding. Could you try again?", 
tag: "bot" 
      }]);
    }
  };

  return (
    <Box sx={{ display: "flex", flexDirection: "column", height: "calc(100vh - 200px)", maxHeight: 600 }}>
      {/* Chat Messages */}
      <Box sx={{ flex: 1, overflow: "auto", p: 2, bgcolor: "#F4F7FC", borderRadius: 2, mb: 2 }}>
        {messages.map((m, i) => (
          <Box
            key={i}
            sx={{
              display: "flex",
              justifyContent: m.tag === "user" ? "flex-end" : "flex-start",
              mb: 2
            }}
          >
            <Box
              sx={{
                maxWidth: "80%",
                p: 2,
                borderRadius: 2,
                bgcolor: m.tag === "user" ? "#1A73E8" : "white",
                color: m.tag === "user" ? "white" : "#1A1A2E",
                border: m.tag === "bot" ? "1px solid #E0E5F2" : "none",
                boxShadow: m.tag === "bot" ? "0 2px 8px rgba(0,0,0,0.06)" : "none",
              }}
            >
              <Typography variant="body2" sx={{ whiteSpace: "pre-wrap" }}>{m.msg}</Typography>
              {m.tag === "bot" && m.parsedItems && m.parsedItems.length > 0 && (
                <Box sx={{ mt: 2, display: "flex", flexDirection: "column", gap: 1 }}>
                  {m.parsedItems.map((item, j) => (
                    <Card key={j} sx={{ maxWidth: 200, bgcolor: "#f5f5f5" }}>
                      <CardContent sx={{ p: 1.5, "&:last-child": { pb: 1.5 } }}>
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
            </Box>
          </Box>
        ))}
        {isTyping && (
          <Box sx={{ display: "flex", gap: 0.5, p: 2, bgcolor: "white", borderRadius: 2, width: "fit-content" }}>
            <Box sx={{ width: 8, height: 8, borderRadius: "50%", bgcolor: "#6B7A99", animation: "pulse 1s infinite" }} />
            <Box sx={{ width: 8, height: 8, borderRadius: "50%", bgcolor: "#6B7A99", animation: "pulse 1s infinite 0.2s" }} />
            <Box sx={{ width: 8, height: 8, borderRadius: "50%", bgcolor: "#6B7A99", animation: "pulse 1s infinite 0.4s" }} />
          </Box>
        )}
        <div ref={messagesEndRef} />
      </Box>

      {/* Quick Options */}
      {buildState.step < 4 && (
        <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap", mb: 2 }}>
          {buildState.step === 0 && ["Light", "Hearty", "Spicy", "Sweet"].map(opt => (
            <Button
              key={opt}
              size="small"
              variant="outlined"
              onClick={() => { setInput(opt); setTimeout(handleSend, 100); }}
              sx={{ borderColor: "#1A73E8", color: "#1A73E8" }}
            >
              {opt}
            </Button>
          ))}
          {buildState.step === 1 && ["Italian", "Asian", "Mexican", "American", "Indian"].map(opt => (
            <Button
              key={opt}
              size="small"
              variant="outlined"
              onClick={() => { setInput(opt); setTimeout(handleSend, 100); }}
              sx={{ borderColor: "#1A73E8", color: "#1A73E8" }}
            >
              {opt}
            </Button>
          ))}
          {buildState.step === 2 && ["None", "Vegetarian", "Vegan", "Gluten-free"].map(opt => (
            <Button
              key={opt}
              size="small"
              variant="outlined"
              onClick={() => { setInput(opt); setTimeout(handleSend, 100); }}
              sx={{ borderColor: "#1A73E8", color: "#1A73E8" }}
            >
              {opt}
            </Button>
          ))}
          {buildState.step === 3 && ["Small", "Regular", "Large"].map(opt => (
            <Button
              key={opt}
              size="small"
              variant="outlined"
              onClick={() => { setInput(opt); setTimeout(handleSend, 100); }}
              sx={{ borderColor: "#1A73E8", color: "#1A73E8" }}
            >
              {opt}
            </Button>
          ))}
        </Box>
      )}

      {/* Input */}
      <Box sx={{ display: "flex", gap: 1 }}>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === "Enter" && handleSend()}
          placeholder="Type your message..."
          style={{
            flex: 1,
            padding: "12px 16px",
            borderRadius: 25,
            border: "2px solid #E0E5F2",
            outline: "none",
            fontSize: "0.9rem",
          }}
        />
        <IconButton
          onClick={handleSend}
          sx={{
            bgcolor: "#1A73E8",
            color: "white",
            width: 48,
            height: 48,
            "&:hover": { bgcolor: "#1557B0" },
          }}
        >
          <SendIcon />
        </IconButton>
      </Box>

      <style>{`
        @keyframes pulse {
          0%, 100% { transform: translateY(0); opacity: 0.7; }
          50% { transform: translateY(-4px); opacity: 1; }
        }
      `}</style>
    </Box>
  );
}

export default function BasicTabs() {
  const [value, setValue] = React.useState(0);
  const [chatOpen, setChatOpen] = React.useState(false);

  const handleChange = (_, newValue) => {
    setValue(newValue);
  };

  const { getProducts } = useAction();

  React.useEffect(() => {
    getProducts();
    // eslint-disable-next-line
  }, []);

  const scrollHandler = () => {
    const displacement = window.innerHeight - (16 / 100) * window.innerHeight;
    window.scrollBy(0, window.scrollY > 0 ? 0 : displacement);
  };

  const handleBuildMeal = () => {
    setValue(3); // Switch to Build Your Meal tab (index 3)
  };

  const products = useSelector((state) => state?.products?.products || {});
  const productKeys = Object.keys(products);
  const categories = productKeys.flatMap(cat => products[cat] || []);

  return (
    <>
      <Box sx={{ width: "100%", minHeight: "90vh" }} className="tabs">
        <Box sx={{ mt: "20px", px: { xs: 1, sm: 2 } }}>
          <Tabs
            value={value}
            onChange={handleChange}
            aria-label="tabs switcher"
            textColor="secondary"
            indicatorColor="secondary"
            variant="scrollable"
            scrollButtons={false}
            allowScrollButtonsMobile
            sx={{
              minHeight: { xs: 44, sm: 48 },
              "& .MuiTabs-scroller": {
                overflowX: "auto",
                overflowY: "hidden"
              },
              "& .MuiTabs-indicator": {
                bgcolor: "#1A73E8"
              }
            }}
          >
            {productKeys.length > 0 ? productKeys.map((cat, idx) => (
              <Tab 
                key={cat}
                label={cat} 
                {...a11yProps(idx)} 
                onClick={scrollHandler}
                sx={{ 
                  minWidth: { xs: "auto", sm: 100 },
                  fontSize: { xs: "0.75rem", sm: "0.875rem" },
                  px: { xs: 1.5, sm: 2 },
                  minHeight: { xs: 44, sm: 48 }
                }} 
              />
            )) : [
              <Tab 
                key="Breakfast"
                label="Breakfast" 
                {...a11yProps(0)} 
                onClick={scrollHandler}
                sx={{ 
                  minWidth: { xs: "auto", sm: 100 },
                  fontSize: { xs: "0.75rem", sm: "0.875rem" },
                  px: { xs: 1.5, sm: 2 },
                  minHeight: { xs: 44, sm: 48 }
                }} 
              />,
              <Tab 
                key="Lunch"
                label="Lunch" 
                {...a11yProps(1)} 
                onClick={scrollHandler}
                sx={{ 
                  minWidth: { xs: "auto", sm: 100 },
                  fontSize: { xs: "0.75rem", sm: "0.875rem" },
                  px: { xs: 1.5, sm: 2 },
                  minHeight: { xs: 44, sm: 48 }
                }} 
              />,
              <Tab 
                key="Dinner"
                label="Dinner" 
                {...a11yProps(2)} 
                onClick={scrollHandler}
                sx={{ 
                  minWidth: { xs: "auto", sm: 100 },
                  fontSize: { xs: "0.75rem", sm: "0.875rem" },
                  px: { xs: 1.5, sm: 2 },
                  minHeight: { xs: 44, sm: 48 }
                }} 
              />
            ]}
            <Tab 
              label="Build Meal" 
              {...a11yProps(productKeys.length > 0 ? productKeys.length : 3)} 
              sx={{ 
                color: "#6B7A99",
                textTransform: "none",
                minWidth: { xs: "auto", sm: 120 },
                fontSize: { xs: "0.75rem", sm: "0.875rem" },
                fontWeight: 500,
                px: { xs: 1.5, sm: 2 },
                minHeight: { xs: 44, sm: 48 },
                "&.Mui-selected": {
                  color: "#1A73E8",
                  fontWeight: 600
                },
                "&:hover": { bgcolor: "rgba(26, 115, 232, 0.08)" }
              }}
            />
          </Tabs>
        </Box>

        {productKeys.length > 0 ? productKeys.map((cat, idx) => (
          <TabPanel key={cat} value={value} index={idx}>
            <GridView products={products[cat]} />
          </TabPanel>
        )) : [
          <TabPanel key="tab0" value={value} index={0}>
            <GridView products={categories} />
          </TabPanel>,
          <TabPanel key="tab1" value={value} index={1}>
            <GridView products={categories} />
          </TabPanel>,
          <TabPanel key="tab2" value={value} index={2}>
            <GridView products={categories} />
          </TabPanel>
        ]}
        
        <TabPanel value={value} index={productKeys.length > 0 ? productKeys.length : 3}>
          <BuildMealChat />
        </TabPanel>

        <Copyright />
      </Box>
    </>
  );
}
