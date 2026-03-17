<template>
  <div
    class="min-h-screen relative overflow-hidden bg-match-gradient flex flex-col items-center justify-center px-4 py-10">
    <div class="pointer-events-none absolute -top-28 -left-24 h-72 w-72 rounded-full bg-azur/20 blur-3xl animate-orb">
    </div>
    <div
      class="pointer-events-none absolute -bottom-24 -right-20 h-80 w-80 rounded-full bg-ember/20 blur-3xl animate-orb-slow">
    </div>
    <div
      class="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_center,rgba(255,255,255,0.06)_0,transparent_55%)] opacity-40">
    </div>

    <header v-if="uiState !== 'shuffling'" class="mb-10 text-center">
      <h1
        class="title-text max-w-[92vw] px-2 text-4xl sm:text-5xl md:text-6xl font-black tracking-tight text-white leading-tight">
        匹配真心肝
      </h1>
    </header>

    <div v-if="uiState === 'input'" class="w-full max-w-xl space-y-6">
      <div class="relative group rounded-2xl border border-white/10 bg-steel/40 p-5 backdrop-blur">
        <div
          class="absolute -inset-0.5 pointer-events-none rounded-2xl bg-azur/20 blur opacity-40 group-hover:opacity-80 transition duration-500">
        </div>
        <textarea v-model="userInput"
          class="mt-3 w-full h-32 bg-black/40 border border-white/10 rounded-xl p-4 text-white focus:border-ember outline-none transition-all resize-none placeholder:text-ash/50"
          placeholder="请输入你的游戏风格/个人性格"></textarea>
      </div>

      <button @click="startMatching"
        class="group w-full bg-azur text-white font-black py-4 uppercase tracking-[0.3em] rounded-2xl border border-white/10 hover:scale-[1.01] transition-all active:scale-95">
        <span class="inline-flex items-center justify-center gap-2">
          匹配^^
        </span>
      </button>
    </div>

    <div v-if="uiState === 'shuffling'" class="flex flex-col items-center gap-4">
      <div class="dot-loader">
        <span></span>
        <span></span>
        <span></span>
      </div>
      <p class="text-ash/80 text-sm tracking-[0.25em]">匹配中。。不准也不要骂我好吧</p>
    </div>

    <div v-if="uiState === 'result'" class="perspective-1000">
      <div class="relative w-[280px] sm:w-[320px] h-[320px] transition-all duration-700 ease-out animate-fade-up">
        <div
          class="absolute inset-0 bg-gradient-to-br from-azur/30 to-black border border-white/15 rounded-3xl flex flex-col items-center justify-center">
          <div class="text-6xl text-white font-black opacity-60">
            ?
          </div>
        </div>

        <div class="absolute inset-0 bg-steel/95 border border-white/20 rounded-3xl overflow-hidden">
          <div
            class="h-2/5 bg-gradient-to-b from-azur/30 to-transparent flex flex-col items-center justify-center relative">
            <div class="text-5xl font-black italic opacity-10 absolute top-2 select-none">
              {{ displayPlayer?.id }}
            </div>
            <div class="z-10 text-center px-4 mb-5">
              <div class="text-3xl font-black tracking-tighter text-white">
                {{ displayPlayer?.name }}
              </div>
            </div>
            <div class="absolute -bottom-20 flex justify-center w-full">
              <div class="h-28 w-28 rounded-2xl border border-white/15 bg-black/40 p-1 shadow-lg">
                <img :src="resolvePhoto(displayPlayer)" :alt="displayPlayer.name"
                  class="h-full w-full rounded-xl object-cover" />
              </div>
            </div>
          </div>

          <div class="p-5 pt-22 space-y-5">
            <div class="space-y-2">
              <div class="flex justify-between items-end">
                <span class="text-[14px] text-ash font-bold">匹配度</span>
                <span class="text-2xl font-black text-white tracking-tighter">{{ formatScore(getScore(displayPlayer))
                }}%</span>
              </div>
              <div class="h-1.5 bg-black/40 rounded-full overflow-hidden border border-white/10">
                <div class="h-full bg-white transition-all duration-1000 ease-out"
                  :style="{ width: getScore(displayPlayer) + '%' }"></div>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div v-if="secondaryCandidates.length" class="mt-6 w-full max-w-sm">
        <div class="text-base uppercase tracking-[0.1em] text-white/70 text-left">
          备用心肝
        </div>
        <div class="mt-3 space-y-3">
          <div v-for="player in secondaryCandidates" :key="player.id"
            class="flex items-center justify-between rounded-2xl border border-white/10 bg-black/30 px-4 py-3">
            <div class="flex items-center gap-3">
              <img :src="resolvePhoto(player)" :alt="player.name"
                class="h-10 w-10 rounded-xl object-cover border border-white/10" />
              <div>
                <div class="text-sm font-semibold text-white">
                  {{ player.name }}
                </div>
              </div>
            </div>
            <div class="text-sm font-black text-white">
              {{ formatScore(getScore(player)) }}%
            </div>
          </div>
        </div>
      </div>
      <p @click="reset" class="mt-5 text-sm text-white/70 text-center cursor-pointer">换个心肝也可以！</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import axios from "axios";

const uiState = ref("input"); // 状态流：input -> shuffling -> result
const userInput = ref("");
const matchedPlayers = ref([]);

const primaryPlayer = computed(() => matchedPlayers.value[0] || null);

const resolvePhoto = (player) => {
  if (!player) return "";
  const photo = player.photo || "";
  if (photo.startsWith("http")) return photo;
  if (photo.startsWith("/")) return photo;
  return `/players/${player.id}.png`;
};

const topTags = computed(() => {
  return (primaryPlayer.value?.hit_tags || []).slice(0, 4);
});

const fallbackPlayer = {
  name: "诗人?",
  id: "anon",
  msg: "场上有人类吗？",
  photo: "/players/anon.png",
};

const displayPlayer = computed(() => primaryPlayer.value || fallbackPlayer);

const secondaryCandidates = computed(() => {
  return matchedPlayers.value
    .slice(1, 3)
    .filter((player) => getScore(player) >= 70);
});

const formatScore = (value) => Math.round(value ?? 0);
const getScore = (player) => player?.final_score ?? player?.total_score ?? 0;

const startMatching = async () => {
  if (!userInput.value.trim()) return;

  uiState.value = "shuffling";
  matchedPlayers.value = [];

  try {
    // 调用本地 FastAPI 后端接口
    const response = await axios.post("http://127.0.0.1:8000/api/match", {
      text: userInput.value,
    });

    // 获取匹配评分最高的选手
    matchedPlayers.value = response.data.data || [];

    setTimeout(() => {
      uiState.value = "result";
    }, 2000);
  } catch (error) {
    console.error("API Error:", error);
    alert("连接后端服务失败，请确保 FastAPI 正在运行并监听 8000 端口");
    uiState.value = "input";
  }
};

const reset = () => {
  uiState.value = "input";
  userInput.value = "";
  matchedPlayers.value = [];
};
</script>

<style>
@keyframes fadeUp {
  0% {
    opacity: 0;
    transform: translateY(12px);
  }

  100% {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-up {
  animation: fadeUp 0.6s ease-out;
}

.perspective-1000 {
  perspective: 1000px;
}

.title-text {
  font-family: "Orbitron", "Zen Kaku Gothic New", sans-serif;
}

.bg-scanline {
  background-image: linear-gradient(120deg,
      rgba(255, 255, 255, 0.08) 0%,
      transparent 40%),
    repeating-linear-gradient(180deg,
      rgba(255, 255, 255, 0.08) 0px,
      rgba(255, 255, 255, 0.08) 1px,
      transparent 1px,
      transparent 6px);
}

.dot-loader {
  display: inline-flex;
  gap: 8px;
  align-items: center;
}

.dot-loader span {
  width: 8px;
  height: 8px;
  background: rgba(255, 255, 255, 0.85);
  border-radius: 9999px;
  animation: dotPulse 1s infinite ease-in-out;
}

.dot-loader span:nth-child(2) {
  animation-delay: 0.15s;
}

.dot-loader span:nth-child(3) {
  animation-delay: 0.3s;
}

@keyframes dotPulse {

  0%,
  80%,
  100% {
    transform: scale(0.6);
    opacity: 0.4;
  }

  40% {
    transform: scale(1);
    opacity: 1;
  }
}

@keyframes orbFloat {

  0%,
  100% {
    transform: translateY(0) scale(1);
  }

  50% {
    transform: translateY(-14px) scale(1.05);
  }
}

.animate-orb {
  animation: orbFloat 6s ease-in-out infinite;
}

.animate-orb-slow {
  animation: orbFloat 8s ease-in-out infinite;
}
</style>
