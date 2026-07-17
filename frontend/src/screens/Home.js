import * as React from "react";
import Body from "../components/Body";
import Tabs from "../components/Tabs";
import Chatbot from "../components/Chatbot";
import ForYouSection from "../components/ForYouSection";

function Home() {
  return (
    <>
      <Body />
      <ForYouSection />
      <Tabs />
      <Chatbot />
    </>
  );
}

export default Home;
