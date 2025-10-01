"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Copy } from "lucide-react";

export default function SellerNewForm() {
  const [discordId, setDiscordId] = useState("");
  const [product, setProduct] = useState("");
  const [price, setPrice] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const [result, setResult] = useState<{ uuid: string } | null>(null);
  const [copied, setCopied] = useState(false);

  // Commission and total logic
  const parsedPrice = parseInt(price, 10);
  const commission =
    !isNaN(parsedPrice) && parsedPrice > 0
      ? Math.max(Math.floor(parsedPrice * 0.01), 1)
      : 0;
  const total =
    !isNaN(parsedPrice) && parsedPrice > 0 ? parsedPrice + commission : 0;

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setResult(null);

    try {
      const res = await fetch("/api/forms/new", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          discordId,
          product,
          price: parsedPrice,
          commission,
        }),
      });

      if (res.ok) {
        const data = await res.json();
        setResult({ uuid: data.id });
        setDiscordId("");
        setProduct("");
        setPrice("");
      } else {
        alert("Error submitting form.");
      }
    } catch (err) {
      alert("Something went wrong.");
    } finally {
      setSubmitting(false);
    }
  }

  function handleCopy() {
    if (result?.uuid) {
      navigator.clipboard.writeText(result.uuid);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    }
  }

  return (
    <div className="flex flex-col items-center min-h-screen px-2 pt-4">
      <form className="w-full max-w-lg p-6 space-y-6" onSubmit={handleSubmit}>
        <div>
          <h1 className="text-2xl font-bold mb-2">Start a New Transaction</h1>
          <p className="text-sm text-gray-600 mb-4">
            Enter your details accurately. You will not be able to edit these
            later. After completing the form, you’ll get an form ID to share
            with your buyer.
          </p>
        </div>
        <div className="space-y-2">
          <Label htmlFor="discordId">Your Discord Username</Label>
          <Input
            id="discordId"
            type="text"
            value={discordId}
            onChange={(e) => setDiscordId(e.target.value)}
            autoComplete="off"
            required
            placeholder="shasherazi"
            disabled={submitting}
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="product">Product Name</Label>
          <Input
            id="product"
            type="text"
            value={product}
            onChange={(e) => setProduct(e.target.value)}
            autoComplete="off"
            required
            placeholder="Keyboard, Mouse, Monitor, etc."
            disabled={submitting}
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="price">Price (PKR)</Label>
          <Input
            id="price"
            type="number"
            min={1}
            step={1}
            value={price}
            onChange={(e) => setPrice(e.target.value)}
            required
            disabled={submitting}
            placeholder="Amount in PKR"
          />
          <small className="block text-xs text-gray-600 mt-1">
            <span>Total (You will receive): Rs. {parsedPrice || 0}</span>
            <br />
            <span>Commission (1%): Rs. {commission}</span>
            <br />
            <span>Total (Buyer pays): Rs. {total}</span>
          </small>
        </div>
        <Button
          type="submit"
          disabled={
            submitting ||
            !discordId.trim() ||
            !product.trim() ||
            isNaN(parsedPrice) ||
            parsedPrice < 1
          }
          className="w-full"
        >
          {submitting ? "Submitting..." : "Create Transaction"}
        </Button>
      </form>

      {result && (
        <Card className="w-full max-w-md shadow-xl">
          <CardHeader>
            <CardTitle>Form ID</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-row items-center gap-2 text-base font-mono">
              <span>{result.uuid}</span>
              <button
                type="button"
                className="p-2 rounded hover:bg-gray-100 transition"
                onClick={handleCopy}
                aria-label="Copy transaction code"
              >
                <Copy size={20} />
              </button>
              {copied && (
                <span className="text-green-600 text-xs ml-2 animate-pulse">
                  Copied!
                </span>
              )}
            </div>
            <p className="mt-2 text-sm text-gray-600">
              Share this code with your buyer so they can also fill out their
              details.
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
