import express from "express";
import OpenAI from "openai";
const app=express(); app.use(express.json());
const ai=new OpenAI({apiKey:process.env.OPENAI_KEY});
app.post("/api/ai", async (req,res)=>{
  const {hz,points,spokes}=req.body;
  const prompt=`Explain the harmonic meaning of ${hz}Hz, ${points} points, ${spokes} spokes in ASIN-HHC context.`;
  const msg=await ai.chat.completions.create({model:"gpt-5",messages:[{role:"user",content:prompt}]});
  res.json({message:msg.choices[0].message.content});
});
app.listen(3000);
