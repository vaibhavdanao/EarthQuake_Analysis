from pyspark.sql import SparkSession
from pyspark.sql.types import *
from pyspark.sql.functions import *

spark = SparkSession.builder.appName("test").getOrCreate()

data = [1,2,3,4,5,null,null]
schema = StructType ([
    StructField("table1",IntegerType(),True)
])

df_table1 = spark.createDataFrame(data=data,schema= schema)

df_table1.join(df_table2,table1_id =table2_id,)