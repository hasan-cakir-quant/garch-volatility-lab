import requests
from bs4 import BeautifulSoup
import re
import pandas as pd
class InvestingCommentary:
    """description of class"""
    def __init__(self,url,page):
        self.url = url
        self.page = page
       
    def __GetContent(self):
        url = self.url+str(self.page)

        headers = {
       'User-Agent': "Mozilla/5.0",
        'Accept': "*/*",
        'Cache-Control': "no-cache",
        'Host': "tr.investing.com",
        'Accept-Encoding': "gzip, deflate",
        'Connection': "keep-alive",
        'cache-control': "no-cache"
        }

        response = requests.request("GET", url, headers=headers)
        return response.text
    def __GetComments(self,content):
        soup = BeautifulSoup(content,"html.parser")
        comments_container = soup.find("div",{"class": "js-comments-wrapper commentsWrapper"})
        comment_list = comments_container.find_all("div",{"class": "comment js-comment"})
        return comment_list
    def __ExtractComment(self,comment):
        result = comment.find("div",{"class": "commentText"}).find("span",{"class":"js-text"})
        return result.getText()
    def __ExtractMemberName(self,comment):
        result = comment.find("span",{"class": "commentUsername"}).find("a")
        return result.getText()
    def __ExtractMemberId(self,comment):
        result = comment.find("span",{"class": "commentUsername"}).find("a")
        href=result.get("href")
        return re.findall('\d+', href )[0]
    def __ExtractDate(self,comment):
        result = comment.find("span",{"class": "js-date"})
        date=result.get("comment-date");
        return date
    def Parse(self):
        df=pd.DataFrame(columns=['Member Id','Member Name','Comment','Date'])
        comments=self.__GetComments(self.__GetContent())
        for comment in comments:
            maincomment=comment.find("div",{"class": "mainComment"});
            try:
            
                df=df.append({
                    'Member Id':self.__ExtractMemberId(maincomment),
                    'Member Name':self.__ExtractMemberName(maincomment),
                    'Comment':self.__ExtractComment(maincomment),
                    'Date':self.__ExtractDate(maincomment)
                    }, ignore_index=True);
            except:
                print("Ex")
        return df
