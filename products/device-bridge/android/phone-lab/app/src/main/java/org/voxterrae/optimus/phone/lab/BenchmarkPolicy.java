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
 // LAB v4: first dimension is batch/prefill, second is single-token generation.
 private static final int[][] PAIRS={{4,4},{6,4},{6,6},{8,4},{8,8}};
 static final int PAIR_COUNT=5;
 static final String SCHEDULE_ID="rotate-abcde-v1";
 static int[] profile(int i){return PAIRS[i].clone();}
 static int[] pairAt(int slot){
  if(slot<0||slot>=PAIR_COUNT*REPEATS)throw new IllegalArgumentException("slot");
  return profile((slot%PAIR_COUNT+slot/PAIR_COUNT)%PAIR_COUNT);
 }
 static boolean allowedPair(int batch,int gen,int thermal,int battery,int available,boolean ram,boolean highOptIn){
  boolean valid=(batch==1&&gen==1)||Arrays.stream(PAIRS).anyMatch(p->p[0]==batch&&p[1]==gen);
  return valid&&allowed(Math.max(batch,gen),thermal,battery,available,ram,highOptIn);
 }
 static boolean selected(int batch,int gen,boolean highOptIn,boolean eightBatch,boolean eightBoth){
  if(batch==4&&gen==4)return true;
  if(!highOptIn)return false;
  if(batch==6&&(gen==4||gen==6))return true;
  return batch==8&&((gen==4&&eightBatch)||(gen==8&&eightBoth));
 }
 // Integer milli tokens per second; missing denominator returns -1, not zero rate.
 static long rate(int tokens,int ms){return ms>0?1000000L*tokens/ms:-1;}
 static long median(long[] values){
  if(values.length!=REPEATS||Arrays.stream(values).anyMatch(n->n<0))return -1;
  long[] sorted=values.clone();Arrays.sort(sorted);return sorted[1];
 }
}
