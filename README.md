![有看到 see-every-frame](assets/banner.jpg)

# 有看到 see-every-frame

影片一秒有 24 格，AI 常常一秒只看 1 格。
這包讓 Claude 把每一格都看過，再告訴你這支片是怎麼剪的。

![一秒攤開的樣子](assets/sample.jpg)

*上面是同一秒的每一格，紅框是換鏡頭。*

## 它會做什麼

1. **攤開每一格**：一秒一張圖，每格都有格號和時間
2. **標出換鏡頭**：電腦先猜，Claude 再用眼睛確認
3. **講給你聽**：看到什麼、怎麼接、哪一刀最值得學

## 開始用

**要先有**
- [Claude Code](https://code.claude.com/docs)
- Python 3.9 以上
- ffmpeg（Mac：`brew install ffmpeg`；Windows：`winget install ffmpeg`）

在 Mac 上測過。Windows 還沒測，遇到問題開 Issue 跟我說。

**裝起來**

```
git clone https://github.com/biho920888-art/see-every-frame.git
cd see-every-frame
pip3 install -r requirements.txt
```

不會用指令：按右上角綠色 **Code → Download ZIP**，解壓縮後用 Claude Code 打開這個資料夾，跟它說「幫我把這個工具需要的東西裝好」。

**拆第一支**

1. 把想學的那支影片放進 `videos/`
2. 在這個資料夾打開 Claude Code，貼這段：

```
幫我拆 videos 裡這支影片的前 5 秒
每一格都要看過，逐秒寫下看到什麼
最後告訴我：最值得學的是哪一刀，在第幾格
沒看到的就說沒看到，不要猜
```

圖和筆記在 `work/影片名/`。

## 接著可以這樣問

- 第 3 秒那個轉場怎麼做的
- 這 5 秒總共幾顆鏡頭，每顆多長
- 你看錯了，回去再看一次那張圖

## 常見問題

**會不會很吃用量？** 一秒大約一張圖，60 格的影片一秒兩張。先從 5 秒開始，不要一次丟整支。

**聲音呢？** 它只看畫面，拍點要你自己聽。

**我的影片會被上傳嗎？** 影片留在你電腦裡。Claude 看的是截圖，截圖會傳給 Claude。

**可以拆別人的片嗎？** 拿來學可以，不要照抄。

想直接叫它剪片：[帥剪 shuai-cut](https://github.com/biho920888-art/shuai-cut)

## 授權

自己用、學習、接案都可以。不可以把工具包本身拿去賣或重新發佈，詳見 [LICENSE](LICENSE)。

---

Marshall HO · Instagram [@l3theshall](https://www.instagram.com/l3theshall/)
拆了哪一支，標記我讓我看。
