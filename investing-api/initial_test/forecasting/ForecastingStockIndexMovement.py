#Book=Successfull Algoritm Trading
#Page=103
"""Forecasts next-day up/down direction for BIST equities: builds lagged-return
features and evaluates several scikit-learn classifiers (LR, LDA, QDA, LSVC,
RSVM, RandomForest), reporting each model's hit rate and confusion matrix."""
import warnings
import sys
warnings.filterwarnings("ignore")
import datetime
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis as LDA#Linear Discriminant Analysis
from sklearn.metrics import confusion_matrix
from sklearn.discriminant_analysis import QuadraticDiscriminantAnalysis as QDA #Quadratic Discriminant Analysis
from sklearn.svm import LinearSVC,SVC
from data.InvestingPriceData import InvestingPriceData

def create_lagged_series(investing_code,start_date,end_date,lags=5):
    """Fetch daily prices for a symbol and build a DataFrame of `lags` prior-day
    percentage returns plus a Direction column (+1 up / -1 down) for the day."""
    dataRequester=InvestingPriceData(investing_code,"D",start_date-datetime.timedelta(days=365),end_date)
    ts=dataRequester.GetResult('DF')

    #Create the new lag data frame
    tslag=pd.DataFrame(index=ts.index)
    tslag["Today"]=ts["Close"]
    tslag["Volume"]=ts["Volume"]

    #Create the shifted lag series of prior trading period close values
    for i in range(0,lags):
        tslag["Lag%s" %str(i+1)]=ts["Close"].shift(i+1)
    #Create return dataframe
    tsret=pd.DataFrame(index=tslag.index)
    tsret["Volume"]=tslag["Volume"]
    tsret["Today"]=tslag["Today"].pct_change()*100.0

    #If any of the values of percentage returns equal zero,set them to
    #a small number (stops issues with QDA model in Scikit-Learn)
    tsret.loc[abs(tsret['Today'])<0.0001, "Today"]=0.0001
    #for i,x in enumerate(tsret["Today"]):
    #    if abs(x)<0.0001:
    #        tsret["Today"][i]=0.001
  
    #Create the lagged percentage return columns
    for i in range(0,lags):
        tsret["Lag%s" % str(i+1)]=\
        tslag["Lag%s" %str(i+1)].pct_change()*100.00

    #Create the "Direction" column (+1 or -1) indicating up/down day
    tsret["Direction"]=np.sign(tsret["Today"])
    tsret=tsret[tsret.index>=start_date]
    return tsret
def calculate_hitrates(equity):
    """Train each classifier on 2014-2016 lagged returns, test on 2017-2018, and
    return a result dict of per-model hit rates and confusion-matrix cells."""
    #Create lag seris of the THYAO
    result={"Data":[],"IsSuccess":True,"ErrorMessage":""}
    try:
        snpret=create_lagged_series(equity["Investing Id"],datetime.datetime(2014,1,1),datetime.datetime(2018,12,31),lags=5)
    
        #Use the prior two days of returns as predictor
        #values,with direction as the response
        X=snpret[["Lag1","Lag2"]]
        y=snpret["Direction"]
        #the test data is split into two parts: before and after 1st January 2018
        start_test=datetime.datetime(2017,1,1)
        X_train=X[X.index<start_test]
        X_test=X[X.index>=start_test]
        y_train=y[y.index<start_test]
        y_test=y[y.index>=start_test]

        #Create the (parametrised) model
        #print("Hit Rates/Confusion Matrices:\n")
        models=[("LR",LogisticRegression(solver='liblinear')),#Logistic Regression
            ("LDA",LDA()),              #Linear Dicriminant Analysers
            ("QDA",QDA()),              #Quadractic Discriminant Analysers
            ("LSVC",LinearSVC(max_iter=1000)),       #Linear Support Vector Classifier
            ("RSVM",SVC(C=1000000.0,cache_size=200,class_weight=None,
                        coef0=0.0,degree=3,gamma=0.0001,kernel="rbf",
                        max_iter=-1,probability=False,random_state=None,shrinking=True,tol=0.001,verbose=False)
            ),#Radial Support Vector Machine
            ("RF",RandomForestClassifier(n_estimators=1000,criterion="gini",max_depth=None,min_samples_leaf=1,max_features="auto",
                                         bootstrap=True,oob_score=False,n_jobs=1,random_state=None,verbose=0))
                                    ]   
    
        #Iterate through model
        for m in models:
            #Train each of the models on the trainig set
            m[1].fit(X_train,y_train)
            #Make an array of predictions on the test set
            pred=m[1].predict(X_test)

            #Output the hit-rate and the confusion matrix for each models
            hit_rate=(m[0],m[1].score(X_test,y_test))
            confusion_mat=confusion_matrix(pred,y_test)
            #print(confusion_mat)
            result["Data"].append(
                {
                    ("Hit rate(%s)" %m[0]):hit_rate[1],
                    ("Confusion Matrix(%s) Ut" % (m[0])):confusion_mat[0][0],
                    ("Confusion Matrix(%s) Uf" % (m[0])):confusion_mat[0][1],
                    ("Confusion Matrix(%s) Df" % (m[0])):confusion_mat[1][0],
                    ("Confusion Matrix(%s) Dt" % (m[0])):confusion_mat[1][1]
                }
                )
          
    except:
        result["IsSuccess"]=False
        result["ErrorMessage"]=sys.exc_info()[0]

    return result

if __name__=="__main__":
    bist_equities=pd.read_excel('BİST Ulusal Tüm Bileşenler.xlsm',sheet_name="BİST Ulusal Tüm Bileşenler", index_col=2)  # replace with the path to your XLSM file
    final_result=pd.DataFrame(index=bist_equities.index)
    #print(final_result)
    for index, row in bist_equities.iterrows():
          print("%s start. Go go go !" %row["Name"])
          final_result.at[index,"Name"]=row["Name"]
          res=calculate_hitrates(row)
          if res["IsSuccess"] is True:
            for rate in res["Data"]:
                for key in rate.keys():
                    final_result.at[index,key]=rate[key]

          else:
            final_result.at[index,"Error"]="There is an error!"
    final_result.to_excel("result.xlsx")
    print(final_result)

'''
Confusion Matrix
[
    Ut  Uf
    Df  Dt
]

Ut=Correctly classified up trend.
Uf=Uncorrectly classified up trend.
Df=Uncorrectly classified down trend.
Dt=Correctly classified down trend.


0.549
[[ 76  69]
 [158 200]]

LDA:
0.551
[[ 76  68]
 [158 201]]

QDA:
0.533
[[ 67  68]
 [167 201]]

0.543
[[ 72  68]
 [162 201]]

RSVM:
0.535
[[ 72  72]
 [162 197]]

RF:
0.511
[[ 86  98]
 [148 171]]

 
'''
    
   
    
   




