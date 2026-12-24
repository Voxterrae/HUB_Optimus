package org.voxterrae.optimus.phone.lab;
import java.util.Arrays;
/** Pure policy, shared by Android preflight and host tests. Thermal NONE=0, LIGHT=1. */
final class BenchmarkPolicy {
 static final int[] PROFILES={1,2,4,6,8};
 static final int REPEATS=3;
 static final int HIGH_MIN_BATTERY=35;
 static final long PAUSE_MS=3000,MAX_BATCH_MS=480000;
 private BenchmarkPolicy(){}
 static boolean allowed(int threads,int thermal,int battery,int available,boolean ram,boolean highOptIn){
  if(Arrays.stream(PROFILES).noneMatch(n->n==threads)||threads>available||!ram||thermal<0||thermal>=2)return false;
  return threads<=4||(highOptIn&&thermal==0&&battery>=HIGH_MIN_BATTERY&&battery<=100);
 }
 // Integer milli tokens per second; missing denominator returns -1, not zero rate.
 static long rate(int tokens,int ms){return ms>0?1000000L*tokens/ms:-1;}
 static long median(long[] values){
  if(values.length!=REPEATS||Arrays.stream(values).anyMatch(n->n<0))return -1;
  long[] sorted=values.clone();Arrays.sort(sorted);return sorted[1];
 }
}
